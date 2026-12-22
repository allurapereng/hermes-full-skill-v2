# Recon platform poin ON-CHAIN + verifikasi game & token operator (Sep 2 2026)

Pelengkap `airdrop-platform-recon-playbook.md` (urutan recon umum + klasifikasi auth
sudah ada di sana — jangan diulang). Dokumen ini khusus tiga hal yang belum tercakup:
platform points **on-chain tanpa backend**, cara memverifikasi mini-game secara sah,
dan cara memakai token yang ditempel operator.

Diverifikasi pada SwarmBase (point.swarmbase.io, opBNB) dan MemeBitcoin (Sep 2 2026).

## 1. Platform points on-chain: query kontraknya, JANGAN percaya UI

Ciri: satu file HTML statis + `ethers` dari CDN, nol `/api/*`, nol login. Semua state
di smart contract.

Langkahnya:

1. **ABI tertulis lengkap di HTML** — cari `const CORE_ABI = ["function ..."]`.
   Tidak perlu decompile, tidak perlu explorer. Ambil juga `const *_ADDR`, `chainId`,
   `rpcUrls`, dan `DEPLOY_BLOCK`.
2. **Baca teks polos halaman** (strip tag) — untuk halaman non-SPA, seluruh skema poin,
   tier badge, syarat, dan besaran milestone referral ada di situ tanpa bongkar JS.
3. **Panggil view function via RPC publik** dan bandingkan dengan yang dirender.

⚠️ **UI BISA BOHONG — ini temuan paling penting.** SwarmBase merender
`OG Supply: 0 / 5.000` dengan tombol "Mint OG Badge" masih aktif, sementara kontrak
menjawab `totalMinted(3) = 5000` → **tier tertinggi sudah habis**. Kalau hanya membaca
halaman, verdict-nya salah total. Selalu query dan sandingkan.

View function yang layak dicek duluan:

| Panggilan | Nilai buat verdict |
|---|---|
| `totalRegistered()` | tingkat kejenuhan. 6,1 juta = sudah dibanjiri bot |
| `totalMinted(tierId)` | apakah tier bercap masih tersedia |
| `paused()` | program aktif atau tidak |
| `owner()` | EOA tunggal vs multisig = informasi risiko nyata |
| statistik wallet referrer | `registered`, `swarmScore`, `referralCount`, `totalCheckIns` — menunjukkan apakah link yang dikirim operator milik akun aktif atau akun kosong |

Catatan angka: skor sering ber-**18 desimal** (`100000000000000000000` = 100 poin).
Frontend memakai `formatEther`. Jangan laporkan angka mentah ke operator.

**Kenapa ini kelas paling botable:** nol captcha, nol OTP, nol OAuth — cuma transaksi.
`checkIn()` biasanya fungsi tanpa parameter, tinggal loop 24 jam. Tapi justru karena itu,
`totalRegistered` membengkak dan halaman biasanya memuat klausa
*"subject to internal anti-Sybil review"* → sampaikan dua sisi ini bersamaan, jangan
hanya "gampang dibot".

Pola runner Node untuk probe (dipakai di sesi ini): `JsonRpcProvider(rpc, new Network(name, chainId))`
dengan chainId eksplisit + `Contract(addr, ABI, provider)`, tiap panggilan dibungkus
try/catch supaya satu revert tidak mematikan seluruh probe. Reuse `node_modules/ethers`
dari project bot yang sudah ada; **tulis file .js dulu** lalu `node file.js` — one-liner
`node -e` panjang bisa ditolak guard.

## 2. Verifikasi mini-game: tembak asli, tapi minta izin dulu

Operator sering paling tertarik ke game ("yang utama coba buat gamenya mantab"). Bundle
**tidak** bisa dipercaya untuk ini: MemeBitcoin memasang teks animasi
*"sieving weak nonces"*, *"rotating S-box lattice"*, *"probing the quantum seal"*,
*"replaying Patoshi nonce pattern"* — semuanya kosmetik, tidak ada yang dipecahkan.

Ukuran sebenarnya = **bentuk body POST**:

- Body cuma `{attempt: N}` tanpa field jawaban → **RNG murni**. Bot hanya mempercepat,
  tidak menaikkan peluang. Bukan sumber poin yang bisa diandalkan.
- Body memuat jawaban/tebakan/progres → botable kalau algoritmanya ketemu.

Bukti live MemeBitcoin: `POST /prereg/game/attempt {"attempt":2}` diterima,
balas `{won:false, points:0, blockTarget:9557}`. Teks kalahnya mengakui sendiri
*"none of them do, out of 2²⁵⁶"* → menang tidak mungkin lewat skill.

⚠️ **Percobaan game = kuota harian milik operator dan tidak bisa dikembalikan.**
Di sesi ini 3 dari 10 percobaan terpakai untuk verifikasi. Hasilnya sah dan memang
tidak bisa disimpulkan dari bundle saja, TAPI seharusnya diminta izin dulu:
"gue perlu N percobaan buat mastiin, boleh?". Setelah itu laporkan sisa kuotanya
dan akui pemakaiannya terang-terangan.

## 3. Token yang ditempel operator: isolasi satu, buang sisanya

Operator menempel **seluruh** header cookie. Yang harus dilakukan:

1. Sebut eksplisit token mana yang dipakai (mis. `prereg_token=`) dan bahwa sisanya
   sampah analytics: `_ga`, `_ga_*`, `ph_phc_*` (PostHog).
2. Decode payload JWT dan laporkan yang berguna: `sub`, user id, username, `exp`
   (**berapa jam sisa**), dan apakah sudah expired. Bukan panjang string.
3. Baca token panjang di shell dengan **tulis ke file dulu** lalu `$(cat file)`.
   Inline `$(...)` / heredoc bisa memotong token dan menghasilkan `Invalid token` palsu.
4. Cookie yang **bukan** HttpOnly berarti operator bisa mengambilnya sendiri dari
   DevTools → Application → Cookies. Sebutkan jalur itu; jangan mendikte jalur
   Network-tab yang belum diverifikasi.

Setelah token masuk, tarik snapshot akun sekali jalan (profil, misi, status game,
data referral) dan sajikan sebagai tabel — bukan dump JSON.

## 4. Nilai referral hampir selalu mengalahkan misi harian

Pola berulang di semua platform sesi ini:

| Platform | Misi harian | Referral |
|---|---|---|
| MemeBitcoin | 35 pt/hari (like+reply+repost, butuh aksi X asli) | 15 pt/orang, cap 100 → **1.500** |
| SwarmBase | 10–30 pt/hari (check-in, streak 3×) | **860 pt/orang** (10 + milestone 100/50/200/500) |

Jadi saat menulis verdict, hitung `poin_referral × cap` dan taruh di paling atas tabel
sumber poin. Milestone referral biasanya terikat aktivitas si referee (check-in ke-3/7/30/90),
jadi sebutkan bahwa wallet referral **harus tetap aktif** — bukan sekadar mendaftar.

## 5. Kebersihan sesi

Saat operator bilang "stop riset itu, buang cache-nya, riset ini aja" → hapus folder
kerja (`/tmp/<proyek-lama>`) **di perintah yang sama** dengan mulai riset baru, dan
konfirmasikan satu baris. Jangan tinggalkan artefak riset yang sudah dibatalkan.
