# On-Chain Points Farming Bots (no API, no login, no captcha)

Kelas proyek airdrop yang **seluruh state-nya di smart contract** — tidak ada backend,
tidak ada API, tidak ada OAuth/OTP/captcha. Contoh terverifikasi: **SwarmBase**
(`point.swarmbase.io`, opBNB chain 204, Sep 2 2026). Frontend cuma 1 file HTML statis
+ `ethers` dari CDN.

Ini kelas yang **paling mudah diotomatisasi** dari semua jenis airdrop — tapi juga
paling gampang salah menilai kalau tidak recon dulu.

---

## 1. RECON DULU: baca kontraknya, jangan percaya frontend

Frontend **bisa bohong**. Kasus nyata SwarmBase:

| | Frontend bilang | Kontrak bilang |
|---|---|---|
| Badge OG supply | `Supply: 0 / 5.000` + tombol "Mint OG Badge" aktif | `totalMinted(3) = 5000` → **HABIS** |

Task list yang operator terima dari teman masih memuat "Mint your OG Badge" — padahal
tier itu sudah tidak mungkin didapat. **Selalu query kontrak sebelum menyusun rencana
task**, dan koreksi task list yang sudah tidak berlaku.

Metrik saturasi yang wajib dibaca sebelum menyarankan ikut/tidak:

```js
core.totalRegistered()      // SwarmBase: 6.150.367 wallet  → sudah dibanjiri bot
nft.totalMinted(1..3)       // Pioneer 5,9jt / Builder 456rb / OG 5.000 (habis)
core.paused()               // kalau true, semua aksi tulis akan revert
```

Kalau `totalRegistered` sudah jutaan **dan** landing page menyebut *"subject to
internal anti-Sybil review"*, sampaikan risikonya eksplisit: bikin banyak wallet
sekali jalan dengan pola identik itu justru yang paling gampang difilter.

## 2. Cara nemu ABI + alamat kontrak tanpa explorer

Frontend statis biasanya menaruh ABI **apa adanya** sebagai array string:

```bash
grep -oE 'const\s+[A-Z_][A-Z0-9_]*\s*=\s*[^;]{0,220};' index.html   # CORE_ADDR, NFT_ADDR, CHAIN_ID, DEPLOY_BLOCK
grep -oE '0x[a-fA-F0-9]{40}' index.html | sort -u                    # kandidat alamat
python3 -c "s=open('index.html').read(); i=s.find('CORE_ABI'); print(repr(s[i-100:i+2600]))"
```

Verifikasi tiap alamat itu benar-benar kontrak (bukan EOA/wallet tim):

```js
const code = await provider.getCode(addr);   // > 2 char = kontrak
await new Contract(addr, ERC20_ABI, p).name();   // cek identitas, boleh revert
await new Contract(addr, ['function owner() view returns (address)'], p).owner();
```

Cek juga `owner()` — kalau satu EOA (bukan multisig) pegang semua kontrak, itu risiko
sentralisasi yang layak disebut ke operator.

⚠️ **Hash 32-byte ≠ alamat.** `grep 0x[a-fA-F0-9]{40}` juga menangkap potongan awal
event-signature hash (`const SIG = "0xe29d...decd6"`). Selalu konfirmasi via `getCode`.

## 3. Skor sering disimpan 18 desimal

SwarmBase menyimpan poin sebagai `uint256` bergaya token:

```
swarmScore = 100000000000000000000   // = 100 poin, BUKAN 1e20 poin
score = Number(formatEther(raw))
```

Kalau lupa, dashboard menampilkan angka astronomis dan semua gate perbandingan
(`score >= 1000` untuk Builder) jadi salah. Komentar di frontend biasanya
menyebutkannya (`// Score stored with 18 decimals`) — cari string `formatEther` /
`1e18` di bundle.

## 4. Arsitektur bot: 7 gate sebelum kirim transaksi

Kunci bot on-chain yang aman = **jangan pernah kirim transaksi yang pasti revert**.
Urutan gate yang terbukti (`lib/chain.js` + `checkin.js` SwarmBase):

| Gate | Cara | Kenapa |
|---|---|---|
| **Simulasi `staticCall`** | `await contract[m].staticCall(...args)` sebelum kirim | Revert ketangkap **tanpa bayar gas**. Bukti live: wallet baru → `revert "Not registered"` |
| Cooldown dari kontrak | baca `lastHiveCheckIn(addr)` + cooldown 24 jam | Jangan pakai jam lokal/state file — sumber kebenaran = `block.timestamp` |
| Saldo gas | skip kalau `< MIN_GAS` (check-in 0.00002, register 0.00005 BNB) | Tx pasti gagal, buang waktu + noise log |
| `paused()` global | cek sekali per siklus, kalau true skip semua | Hemat seluruh siklus |
| `registered(addr)` | skip wallet yang belum daftar | Alasan revert paling umum |
| Normalisasi `0x` | strip `0x0x` berulang lalu pastikan satu prefix | `Wallet.createRandom().privateKey` SUDAH ada `0x` — pernah bikin bot Nuxaris rusak total |
| Estimasi gas +25% | `estimateGas() * 125n / 100n`, fallback 300000n | Hindari out-of-gas |

Provider WAJIB pakai `Network` eksplisit + fallback beberapa RPC:

```js
new JsonRpcProvider(rpc, new Network('opBNB', 204), { staticNetwork: new Network('opBNB', 204) })
```

Tanpa `Network` eksplisit, ethers spam `failed to detect network` tiap detik
(pelajaran dari bot Nuxaris, berulang di sini).

## 5. Daemon: interval cek ≠ interval aksi

Cooldown 24 jam, tapi daemon cek tiap **15 menit**. Alasannya: begitu jendela
buka, langsung tertangkap tanpa perlu menghitung waktu tidur yang presisi. Karena
gate cooldown dibaca dari kontrak, cek yang sering **tidak** membuang gas — cuma
panggilan `view` gratis.

Mode wajib ada: `--dry-run` (simulasi, nol tx) dan `--daemon` (loop untuk PM2).

## 6. `test-live.js` — 23 assertion read-only sebelum wallet diisi gas

Pola yang terbukti: satu skrip yang menguji **semua jalur baca** terhadap kontrak
sungguhan, nol transaksi, sebelum operator mengirim dana. Yang diuji:

1. RPC nyambung + `chainId` benar
2. Kedua kontrak punya bytecode
3. ABI global kebaca (`paused`, `totalRegistered`, `totalMinted`)
4. **Akun yang SUDAH terdaftar** — ini yang membuktikan decoding benar, bukan
   nilai default 0. Cek skor 18-desimal, streak, `lastCheckIn`, badge, cooldown
5. Akun kosong random → semua nol/false, bukan error
6. Normalisasi private key: dengan `0x`, tanpa `0x`, dan **double `0x`** → tiga-tiganya
   harus menghasilkan alamat yang sama
7. **Simulasi `staticCall` harus DITOLAK** untuk wallet belum terdaftar (bukti gate
   hidup, bukan teori)

Hasil SwarmBase: `23 LULUS, 0 GAGAL` — termasuk `revert "Not registered"` yang
membuktikan gate simulasi beneran jalan.

⚠️ Bersihkan wallet uji dari `config/wallets.json` setelah tes selesai, jangan
tinggalkan di file operator.

## 7. Yang belum terverifikasi harus disebut

Semua jalur baca + simulasi bisa lulus 100% dan tetap **belum membuktikan transaksi
tulis berhasil**. Kalau wallet operator belum ada gas, katakan terus terang:
"transaksi tulis belum pernah dieksekusi asli, kirim tx pertama setelah gas diisi
dan saya berikan tx hash sebagai bukti." Jangan sebut bot "terverifikasi penuh".

## 8. Struktur file yang dipakai

```
swarmbase-bot/
├── checkin.js        # daemon daily check-in (inti)
├── register.js       # register + mint badge yang layak (baca getEligibility, jangan asumsi)
├── gen-wallets.js    # generate wallet referral — APPEND, jangan nimpa
├── status.js         # read-only, gratis
├── test-live.js      # 23 assertion ke kontrak asli
├── lib/{constants,chain,store}.js
├── config/wallets.json        # chmod 600 (private key + mnemonic)
└── data/checkin-log.jsonl     # catatan permanen: tx hash + poin
```

`gen-wallets.js` wajib **append + cari nomor urut label terakhir**, jangan pernah
menimpa wallet yang sudah ada.

## 9. Ekonomi referral: hitung nilai per wallet, bukan jumlah wallet

SwarmBase: +10 saat daftar, lalu milestone +100 (check-in ke-3), +50 (ke-7),
+200 (ke-30), +500 (ke-90) = **+860 per referral aktif**, cap 100.

Implikasinya: **wallet yang dirawat sampai milestone jauh lebih bernilai daripada
banyak wallet yang cuma daftar lalu mati.** 10 wallet aktif (8.600 poin) mengalahkan
100 wallet mati (1.000 poin) — dan polanya jauh lebih sulit difilter anti-Sybil.
Sampaikan angka ini ke operator, jangan cuma "hati-hati sybil".
