# Entry-Gate Data Sources

Setiap gerbang di bawah ini harus bisa dijawab **tanpa API key** dan dalam hitungan detik,
karena gerbang berjalan di jalur kritis sebelum beli.

## 1. Umur akun X (harus asli + umur ≤ N minggu)

- Endpoint: `GET https://api.fxtwitter.com/<handle>` (JSON, gratis, tanpa key).
  Ambil `user.joined` — contoh format: `Sun Feb 05 14:37:57 +0000 2023`.
- Field `user.id` adalah **snowflake**: umur akun bisa dihitung dari ID-nya kalau `joined` kosong.
  Twitter epoch = `1288834974657` ms; waktu buat ≈ `(id >> 22) + 1288834974657`.
- `api.vxtwitter.com` mengembalikan **403** — pakai fxtwitter.
- "Asli" bukan cuma umur: tambahkan cek foto profil, banner, jumlah tweet, dan apakah bio cocok
  dengan nama token. Akun baru-kosong dengan umur pas-pasan adalah pola burner.
- Kegagalan API pihak ketiga harus punya kebijakan eksplisit: fail-closed (skip koin) atau fail-open
  (lanjut). Default aman = fail-closed, dan katakan itu ke operator.
- **Ukur sumbernya secara terisolasi sebelum menyalahkannya.** fxtwitter terukur **0,30 detik serial**
  dan **0,43 detik untuk 6 handle paralel**. Kalau gerbang umur melaporkan timeout sementara satu
  panggilan langsung secepat itu, biang masalahnya di PEMANGGIL — kolam thread, semaphore, atau
  anggaran waktu — bukan di API-nya. Lihat pitfall kolam thread di
  `pumpfun-solana-sniper-verified.md` §7.

## 2. Umur domain (harus asli + umur ≤ N minggu)

- **Jangan pakai `rdap.org` sebagai jalur utama, dan JANGAN hardcode tabel registry per-TLD.**
  Ambil bootstrap resmi IANA sekali: `GET https://data.iana.org/rdap/dns.json` → peta
  `TLD → base RDAP` (±1.200 TLD, ±0,06 detik). Simpan ke disk, segarkan mingguan. Lalu panggil
  registry **langsung**: `<base>domain/<d>`.
- WHY: `rdap.org` cuma perantara yang mengalihkan (2 hop). Terukur: `.fun` lewat rdap.org
  **2-3,7 detik** — sering melewati anggaran waktu gerbang dan terbaca sebagai "tak terbaca" —
  sementara langsung ke `rdap.radix.host` cuma **0,9-1,6 detik** (`.com` lewat verisign 0,23 detik).
- **Tabel hardcode per-TLD itu ranjau.** Entri `.fun` pernah ditulis `rdap.nic.fun` (SALAH —
  registry aslinya `rdap.radix.host`), jadi SEMUA token `.fun` — TLD paling umum di pump.fun —
  diam-diam jatuh ke jalur lambat dan mayoritas gagal gerbang. Bootstrap IANA menutup seluruh
  kelas kesalahan ini sekaligus.
- Ambil `events[eventAction ~= "regist"].eventDate`.
- Registry membalas **404** kalau domainnya tidak terdaftar (expired/baru dihapus) — itu sinyal
  tersendiri, bukan error alat. Jalur 404 juga paling lambat (rantai fallback mencoba beberapa URL),
  jadi **cache hasil negatifnya juga**, bukan cuma yang positif (TTL ±1 jam).
- Sediakan fallback berantai (registry → perantara) untuk TLD yang tak ada di bootstrap.

## 3. "Domain & handle X belum pernah dipakai di token mana pun"

Tidak ada index publik untuk ini. **Bangun sendiri:**

- Crawl feed historis tiap launchpad (mis. `/api/launches`, atau event create on-chain) dan catat
  pemetaan `domain → CA` serta `x-handle → CA` di DB lokal.
- Setiap token baru dicek: domain/handle-nya sudah ada di index atau belum.
- **Catat referensi untuk SEMUA token yang masuk gerbang — yang lolos DAN yang gugur.** Kalau cuma
  yang lolos yang dicatat, index jadi buta terhadap token yang paling sering memakai ulang handle.
- **Lacak akun X pakai ID NUMERIK (`user.id`), bukan handle.** Handle bisa diganti dalam hitungan
  detik dan pelakunya lolos begitu saja; ID tidak pernah berubah. Simpan `xid → handles, mints,
  renames`, lalu tolak kalau: (a) ID ini sudah muncul di token LAIN — termasuk sesudah ganti nama,
  atau (b) jumlah ganti nama sudah melewati batas yang diminta operator (mis. >2x).
- Cara menghitung ganti nama: mulai dari `len(handles) - 1` (tiap handle berbeda yang pernah
  terlihat = satu kali ganti nama), plus 1 kalau handle yang sekarang belum ada di daftar.
- **Nol ongkos tambahan:** `api.fxtwitter.com/<handle>` yang sudah dipanggil gerbang umur memuat
  `user.id` dan `user.screen_name`. Simpan keduanya di hasil gerbang umur, lalu pakai di gerbang
  reuse — gerbang umur dan reuse-ID berbagi SATU panggilan yang sama.
- Kalau `user.id` kosong (API gagal), lewati gerbang ID alih-alih memblokir — jangan gandakan
  hukuman kegagalan jaringan.
- Lapis pembanding: **Wayback CDX** — `http://web.archive.org/cdx/search/cdx?url=<d>&output=json`.
  Kalau domain sudah terarsip SEBELUM token ini lahir, berarti domain itu punya kehidupan sebelumnya.
- Keterbatasan yang wajib disampaikan: index hanya sekuat cakupan crawl-nya. Hari pertama belum punya
  memori; seeding historis harus dijalankan lebih dulu sebelum gerbangnya berarti.
- Sumber sosial (link X/website) sering **tidak ada di feed launch** — ambil dari metadata URI
  (mis. `gateway.irys.xyz/...`) atau dari on-chain saat create.

## 4. Wallet dev hanya pernah deploy 1 koin

- Sepenuhnya on-chain, nol ketergantungan pihak ketiga. Jadikan gerbang utama, bukan pelengkap.

### Cara EXACT: satu panggilan `getProgramAccounts`

Di pump.fun tiap koin punya akun bonding-curve, dan **alamat creator disimpan di dalamnya**.
Offsetnya **49** = 8 discriminator + 1 `complete` + 8 virtual-SOL + 32 pubkey creator.

```
POST <rpc> {"jsonrpc":"2.0","id":1,"method":"getProgramAccounts",
 "params":["6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P", {
   "encoding":"base64",
   "dataSlice":{"offset":0,"length":0},                    // nol byte -> ringan
   "filters":[{"memcmp":{"offset":49,"bytes":"<creator>"}}]}]}
```

- Hasil = daftar akun bonding-curve milik creator itu. `len - (1 kalau kurva token INI ada di
  hasilnya) = jumlah koin lain`. ≥1 koin lain → buang.
- `dataSlice` nol byte itu kuncinya: cuma pubkey yang dikirim, bukan seluruh isi akun — SANGAT
  ringan dan jalan di RPC gratis.
- **Batch** beberapa creator sekaligus lewat array JSON-RPC — bukan satu request per token.
- Cache per creator dengan TTL panjang (jam-an); satu dev biasanya cuma muncul sekali.
- Batasi konkurensi dengan semaphore kecil (2 sudah cukup) — GPA itu query berat di sisi RPC.
- Verifikasi offsetnya kalau ragu: derive PDA `find_program_address([b"bonding-curve", mint])`,
  taruh di hasil, dan pastikan pubkey-nya muncul. Kalau salah offset, hasilnya **0 koin** untuk
  SEMUA wallet — itu tanda offsetnya meleset, bukan tanda devnya bersih.
- Kalau RPC ngadat: **jangan blokir**. Jatuhkan ke indeks lokal (lihat di bawah) dan tandai
  hasilnya `verified=false`.

### Yang JANGAN dipakai

- **`getSignaturesForAddress` + hitung jumlah transaksi.** Terukur: jumlah tx **bukan pembeda**
  (dev yang cuma deploy 1 koin ada yang punya 1000+ tx), dan menarik `getTransaction` massal
  membuat RPC gratis kena **429 setelah ±6 panggilan**. Hasilnya gerbang yang lambat DAN salah.
- Jangan juga menganggap tx pertama di riwayat wallet = tx create; wallet dev biasanya sudah
  melakukan swap pAMM sebelum/sesudahnya.

### Lapis kedua: indeks lokal

GPA cuma melihat kurva yang **masih ada di rantai**. Koin yang kurvanya sudah migrasi/hilang
lolos dari hitungan. Simpan pemetaan `creator → daftar mint` di index lokal saat tiap token
masuk, dan tolak kalau ada mint lain. Gabungan keduanya: lokal instan sebagai penjaga pertama,
GPA sebagai pembuktian EXACT.

- Catatan: dev bisa punya banyak wallet. Gerbang ini memeriksa wallet pencipta, bukan seluruh
  jaringan wallet dev; sebut batas ini ke operator.

## 5. Bot analisa risiko pihak ketiga

`@RickBurpBot`, `@tokenscan`, dan sejenisnya **hanya hidup sebagai bot Telegram** — situs
`rickbot.xyz` / `tokenscan.xyz` adalah domain parkir / dijual, bukan API. Lihat aturan integrasinya
di SKILL.md (butuh userbot; jadikan alarm paralel, bukan gerbang pemblokir).

## 6. Cek domain hidup/mati

- `GET https://dns.google/resolve?name=<d>&type=A` → `Status: 3` = **NXDOMAIN** (domain tidak ada).
- Cloudflare DoH (`cloudflare-dns.com/dns-query`) mulai membalas HTTP 400 setelah beberapa query
  cepat dalam satu sesi — pindah ke `dns.google` untuk verifikasi kedua.
- Selalu cek **dua resolver berbeda** sebelum menyatakan sebuah proyek mati.
