# Sisir PUMP & DUMP retroaktif + batas perekam

Aturan operator (9 Okt 2026): koin yang pernah **naik >= $7.000 mcap lalu turun
< $3.800 dalam <= 60 detik** -> wallet **pembeli #1 & #2** masuk daftar wallet
jahat. `pumpdump_aturan` di `config/sniper.json` (bentuk LIST, yang pertama kena
yang dipakai):

```json
"pumpdump_aturan": [ {"atas":7000,"bawah":3800,"detik":60},
                    {"atas":10000,"bawah":4000,"detik":60} ]
```

## Sumber data mana yang JUJUR (urut nilai)

1. **Perekam lokal `data/pumpdump-sejarah.json` -> `sejarah`** — `{mint: [[ts, mcap], ...]}`
sampel tiap ~20 detik. Ini satu-satunya sumber yang punya resolusi cukup buat
"jatuh < $3.8k dalam 60 detik" pada koin yang sudah lewat. Pakai
`PD.periksa(sampel, atas, bawah, detik)` (fungsi murni, tanpa jaringan).
2. **GeckoTerminal candle 1 menit** — TERNYATA Cuma menyimpan **2-9 batang
(6-13 menit)** untuk pool pump.fun; percobaan lain balas `tanpa candle`/404.
Artinya GeckoTidak bisa dipakai menyisir pump&dump yang sudah lewat beberapa
menit. Jangan habiskan jam di jalur ini. Rate limit gratisnya juga ketat:
~2 panggilan per koin, jeda 2,6 s masih dibalas **http 429** -> jadmin >= 6 s.
Kalau tetap dipakai: `total_supply` Gecko itu satuan TERKECIL -> mcap =
harga x total_supply / 10^decimals (kalau tidak, mcap membengkak 10^6x).
3. **Registri luas** (`data/lebar-seen.json` dkk) — ~14.5 ribu koin PERNAH
dipantau (dari 83 ribu koin yang discan). Sisanya debu yang gagal saringan
dalam sekejap; tidak ada gunanya disisir.

## Cacat perekam yang bikin jejak lama hilang (SUDAH DITAMBAL)

`_rekam_mcap()` dulu pakai batas MATI: `len(a) > 80` (26 menit) dan
`len(_s) > 300` (koin). Efeknya: koin yang dirampok 40 menit lalu jejaknya
sudah dibuang -> sisir retro hanya nemu 1 koin dari 162 seri yang tersisa.
Sekarang batas itu dibaca dari config: `pumpdump_max_sampel` (bawaan **240** =
80 menit) dan `pumpdump_max_koin` (bawaan **1500**). Rumus pembuangan:
`_lebih = len(_s) - _mk` lalu buang `_lebih` koin TERTUA (urutan `meta.ts`).

## Daftar jahat auto sudah dimuat saat BOOT — tapi butuh RESTART

`orchestrator` (~baris 243) sudah membaca `data/wallet-jahat-auto.json` dan
menggabungkannya dengan daftar manual -> `CekJahat.set_daftar()`. Baris itu
TIDAK kelihatan kalau di-grep dengan `wallet_jahat` (garis bawah) sebab nama
berkasnya pakai TANDA HUBUNG `wallet-jahat-auto.json`. Jadi: hasil backfill
baru berlaku setelah bot direstart; jangan simpulkan "ada lubang" dari grep
yang meleset.

## Alat

- `tools/sisir_pumpdump.py` — sisir seri lokal; `--tandai` buat eksekusi,
  `--atas/--bawah/--detik` buat ganti aturan. Kena 1 koin (KERNEL, $7.115 ->
  $3.581 dalam 41 s) dan evaluator bot sendiri juga sepakat.
- `tools/sisir_gecko.py` — cadangan candle; `--pantauan` biar hanya koin
  pantauan, `--jeda 6`, `--batas N`, dan peta kemajuan `data/sisir-gecko.json`
  (tahan-putus, aman dijalankan ulang).
- `tools/probe_gecko.py` / `tools/probe_gecko_umur.py` — bukti kedalaman riwayat
  Gecko (jangan percaya tebakan).
- `tools/recon_pumpdump.py` — bentuk semua berkas data + skema index.db.

Catatan tanda pembeli: `detektif.pembeli_awal(mint, jumlah=2)` balikin
`rank 1` dan `rank 2`; `_tandai_jahat_pumpdump` menyimpan `rank` di tiap entri
sehingga #1 dan #2 bisa dibedakan tanpa mengubah gerbang beli.
