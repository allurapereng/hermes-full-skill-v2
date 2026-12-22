# Filter Wallet Jahat (blacklist pemegang) — Solana sniper

Fitur: daftar alamat yang kalau muncul sebagai PEMEGANG sebuah koin:
- koin belum dibeli -> JANGAN beli (buang + notif)
- koin sudah dibeli -> JUAL SEMUA segera + notif `☠️ BOT JAHAT TERDETEKSI`

## Kenapa butuh DUA lapis cek

| Lapis | Cara | Biaya | Kapan dipakai |
|---|---|---|---|
| CEPAT | hitung ATA tiap wallet jahat -> satu `getMultipleAccounts` (dataSlice offset 64 len 8 = saldo) | 1-2 RPC | posisi terbuka tiap 20s |
| DALAM | enumerasi SEMUA pemegang: `getProgramAccounts` filter memcmp offset 0 = mint, dataSlice offset **32** len 40 (32B owner + 8B saldo) | 2 RPC (SPL + Token-2022) | sebelum BELI + tiap 60s |

Bukti empiris (uji live 9 Okt 2026, mint nyata):
- `CoLySgHb…` -> dua lapis sama-sama nangkep holder
- `9rcoxfoLPW5s…` -> **lapis CEPAT melewatkan** holder (akun tokennya bukan ATA standar — PDA/kurva), lapis DALAM nangkep

Kesimpulan: ATA-only tidak cukup. Pemegang lewat akun non-standar (PDA, akun buatan program)
hanya ketangkep dengan enumerasi penuh.

## Aturan gagal-baca (penting, jangan dibalik)

- jalur **BELI**: fail-closed. Gagal baca pemegang = JANGAN beli. (`[JAHAT-RAGU]`)
- jalur **JUAL**: fail-open. Gagal baca = TAHAN, jangan panik jual tanpa bukti.

## Titik sambung di orchestrator (bot ini)

1. `__init__`: `self.jahat = CekJahat(self.cfg.get("wallet_jahat"))`
2. `_buka` (sebelum `V.open_long`): kalau `detail` tidak kosong -> `_tandai_beli(mint)` + notif + `return`
3. `_periksa` (sebelum `decide`): kalau `detail` tidak kosong -> `act = ("JAHAT", 1.0)`
   sehingga memakai SELURUH jalur jual yang sudah terbukti (book.note -> _tutup -> risk.on_close)
4. `_notif_jahat` -> `self._notif(teks)` (panel.notif, bukan panel.kirim)
5. banner: tampilkan jumlah wallet dipantau (bukti hidup buat operator)

Trik: jangan duplikasi logika jual. Set `act = ("JAHAT", 1.0)` dan biarkan jalur
penutupan yang ada yang jalan — alasan `JAHAT` otomatis tercatat di riwayat + notif tutup.

## Auto-isi daftar: panen pembeli paling awal dari koin yang rontok

Koin yang kita beli lalu rontok <= -50% = jejak wallet yang kabur duluan. Pembeli
paling awal (#1 & #2) ditandai wallet jahat -> daftar tumbuh sendiri tiap kali kena rug.

Cara ambil pembeli paling awal (RPC gratis):
1. `getSignaturesForAddress(mint, {limit: 400})` -> balikannya PALING BARU dulu, `reversed()`.
2. Buang tx dengan `err != null`.
3. `getTransaction(sig, {maxSupportedTransactionVersion: 0, encoding: 'jsonParsed'})`
   untuk ~10 tx PALING TUA -> ambil `accountKeys[].signer == true` (pembeli selalu signer;
   program/kurva/pool tidak pernah signer) -> 1 pembeli teratas per transaksi.
4. Lewati transaksi PALING TUA (itu tx pembuatan token = si pembuat koin).

### Pitfall RPC gratis (WAJIB, ini yang bikin fitur pertama gagal)
- `getSignaturesForAddress` jalan lancar, TAPI `getTransaction` **dibatasi per-metode**:
  digebrak tanpa jeda -> 429 `Too many requests for a specific RPC call`, dan hasilnya
  balik `None` (kalau tidak di-retry, loop cuma menghasilkan 0 pembeli dan pesan menyesatkan
  "signer kosong").
- Solusi terbukti: jeda ~0,35s antar `getTransaction`, retry 3x, dan GANTIAN 2 endpoint
  (`api.mainnet-beta.solana.com` + `solana-rpc.publicnode.com`). Setelah itu 105-182 tx terbaca.
- Contoh temuan nyata: FIX6900 -77% -> #1 `cqVSBkuQ...`; DEAR -62,9% -> #1 `6UsENWjb...` +
  #2 `3usq7DV7...` (slot sama = satu bundle); satu wallet `2UcS1C7Po...` jadi pembeli #1 di
  DUA koin rontok berbeda = tukang rug, sinyal paling kuat.
- Buang juga PDA bonding-curve pump.fun: `find_program_address([b"bonding-curve", mint], PUMP)`.

### Simpan & muat
- Hasil panen ke `data/wallet-jahat-auto.json` (0600), dimuat saat boot digabung dengan
  daftar manual operator; hitungan daftar ditampilkan di banner (bukti hidup buat operator).
- Hook otomatis: di AKHIR `_tutup()` — hitung `(realized_sol - entry_sol)/entry_sol <= -0.50`
  lalu `asyncio.create_task(...)` (background, jangan blokir loop jual).
- Jangan taruh hook di AWAL `_tutup()`: `realized_sol` belum dihitung di situ (masih 0).

### Batasan yang harus jujur disampaikan
Gerbang cuma melihat wallet yang SEDANG memegang. Rugger yang sudah kabur tidak kelihatan —
tapi justru itu intinya: begitu dia masuk koin berikutnya, cek DALAM sebelum beli menangkapnya.

## Ambang panen & jalur cek (versi operator: ambang -40%)

- Ambang panen JANGAN di-hardcode: simpan di config `jahat_rugi_pct` (operator minta 0,40 =
  rugi di atas 40%). Hook di ekor `_tutup()` baca dari config.
- Jangkauan cek jadi TIGA jalur:
  1. **sebelum BELI** — cek DALAM, fail-closed (`[JAHAT-BATAL]` / `[JAHAT-RAGU]`).
  2. **posisi terbuka** — cepat 20s / dalam 60s; ketemu = `act = ("JAHAT", 1.0)` -> JUAL SEMUA.
  3. **koin PANTAUAN (skor rendah, dibuang dari jendela, atau layak-beli)** — ini penting:
     koin yang tidak jadi dibeli pun harus dicek, karena justru di situ wallet jahat kelihatan.
     Implementasi: task `_sweep_jahat()` terpisah (bukan menempel di loop mcap yang rumit),
     tiap `jahat_sweep_sec` (120s) ambil `jahat_sweep_jumlah` (4) koin bergilir dari
     `self.pantau_scan` + `_muat_lolos()` -> `_cekJahatPantau()`.
- `_cekJahatPantau()`: throttle per mint `jahat_pantau_detik` (90s) + dedupe notif per mint
  (`self._jh_notif` set) supaya operator tidak dibanjiri notif koin yang sama.
- Notif pantau WAJIB memakai `_blok_koin(te, v)` yang sama dengan notif lain (CA, X, skor,
  hasil anti-rug) — operator minta "info lengkap seperti notif lainnya".
- Rekam dari `_muat_lolos()` cuma dict JSON (tidak ada objek `te`), jadi bikin `SimpleNamespace`
  dengan symbol/name/mint/source/chain/raw sebelum dipakai `_blok_koin`.

## Tambah wallet manual (perintah berulang operator: "masukan wallet ini ke list wallet jahat")

Empat langkah. Menempel alamat ke JSON saja tidak cukup dan tidak bisa dibuktikan:

1. **Sahkan alamat dulu** — decode base58; alamat Solana yang benar = **32 byte (44 huruf)**.
   Alamat salah ketik tidak memicu error apa pun: cek pemegang cuma tidak akan pernah cocok,
   jadi filternya tampak hidup tapi buta. Tolak yang bukan base58 / bukan 32 byte SEBELUM
   menyentuh config.
2. **Append ke daftar manual di config** — idempoten (lewati kalau alamat sudah ada) dan backup
   dulu. Bikin ini sebagai skrip kecil berargumen alamat: perintah ini datang berulang, jangan
   ditulis ulang tiap kali (dan jangan diedit tangan di file JSON besar).
3. **RESTART proses.** Daftar dibaca sekali saat boot; menulis file saja tidak mengubah proses
   yang sedang jalan — aturan yang sama dengan reset hitungan (harus lewat prosesnya sendiri atau
   stop → ubah → start).
4. **Buktikan dengan angka, lalu laporkan pecahannya.** Banner boot
   `FILTER JAHAT : N wallet jahat dipantau` = manual + otomatis; sebut manual · otomatis · total
   (mis. `manual 14 · otomatis 21 · total 35`) plus nomor urut entri barunya, supaya operator tahu
   alamatnya benar-benar masuk — bukan cuma "sudah gue tambahin". Bukti pendukung: baris
   `[JAHAT-PEMBELI-CACHE]` / `[JAHAT-PANTAU]` setelah restart = filternya memang menggigit.

## Jebakan yang sudah kena


- `self._cache = {}` harus di-set SEBELUM `set_daftar()` yang memanggil `_cache.clear()`.
- Cek pemasangan patch pakai `"NAMAMETHOD" not in s` GAGAL kalau pemanggilan method sudah
  disisipkan lebih dulu: pengecekan lolos, definisi method tidak pernah ditambahkan.
  Selalu cek `"async def _notif_jahat" not in s`, bukan `"_notif_jahat" in s`.
- Baris banner yang ditulis sebagai f-string telanjang (tanpa `self.log(...)`) itu sintaks sah
  Python tapi TIDAK PERNAH diprint — selalu pastikan pembungkus `self.log(...)`.
- Persen kepemilikan bisa >100% kalau satuan `getTokenSupply` beda -> batasi 100%.
- Cache hasil per (mint, dalam) TTL 20s supaya RPC gratis tidak kena rate-limit.
