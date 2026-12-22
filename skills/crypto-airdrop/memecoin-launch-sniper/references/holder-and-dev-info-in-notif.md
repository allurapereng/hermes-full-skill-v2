# Info pemegang & dev di notifikasi "LAYAK BELI"

Latar: notif sempat menampilkan `👥 pemegang: <i>belum kebaca</i>` dan
`👷 dev deploy: ? (belum kebaca)` terus-menerus. Dua akarnya BEDA dan keduanya
cacat TAMPILAN — gerbang beli tidak perlu disentuh.

## 1. Kunci hasil gerbang sering BEDA dengan kunci yang dibaca modul tampilan

`g4_dev` (Solana) mengembalikan `{ok, count, reason, verified}` — TIDAK ada
`dev_coins`. Kunci `dev_coins` cuma dipakai jalur "gerbang dilewati"
(Pons/Robinhood). Akibatnya modul notif membaca kunci yang tak pernah ditulis
untuk Solana → `? (belum kebaca)` selamanya, tanpa error apa pun.

Aturan: sebelum menyimpulkan "data kosong", jalankan `grep -rn "<nama kunci>"`
untuk melihat SIAPA yang MENULIS kunci itu. Ambil nilai dari kunci asli, dengan
cadangan: `dev_n = dev.get("dev_coins") if ... is not None else dev.get("count")`.
Bedakan tampilannya: `(on-chain)` kalau `verified`, `(indeks)` kalau tidak,
`(gerbang dilewati)` untuk chain lain — operator bisa menilai sendiri bobotnya.

## 2. Umur domain/X kosong gara-gara ANGGARAN gerbang (bukan data tak ada)

Gerbang umur punya anggaran ~2,5 detik; RDAP (3 percobaan × 6 s) dan fxTwitter
sering lebih lambat. Gerbangnya tetap "lolos" (ada toleransi), TAPI field
`age_days` tidak terisi → modul tampilan yang syaratnya "umur ≤ N hari" menolak
koin bersih secara SENYAP (fail-closed).

Perbaikan: di modul tampilan (bukan gerbang beli), kalau `age_days is None`,
ambil ulang sendiri dengan timeout longgar (`asyncio.wait_for(asyncio.to_thread(
DA.check, dom, 3650.0, 8), timeout=14)`), lalu tulis hasilnya ke `v.gates`.
Modul ini jalan per-KANDIDAT (jarang), jadi biayanya murah.

## 3. "Jumlah pemegang" mentah itu MENIPU — dua sumber polusi

Kasus nyata (mint `9ztRFRY…pump`): 26 akun token, tapi
- akun KURVA bonding pegang 99,9%,
- cuma 1 pembeli asli (0,1%),
- 24 akun sisanya saldo NOL.
Angka notif lama: `pemegang: 30 · top10 100.0%` — menyesatkan.

Dua hal wajib:
1. **Buang akun kurva/pool.** Kalau `te.bonding_curve` kosong (sumber
   pumpportal/DexScreener sering tidak mengisinya), HITUNG SENDIRI alamat
   kurvanya — `dev.kurva_pda(mint)` (PDA `find_program_address([b"bonding-curve",
   mint], PUMP)`). Tanpa ini kurva selalu jadi "pemegang terbesar" dan
   `top10` palsu 100%.
2. **Saring akun saldo nol** dari HITUNGAN TAMPILAN saja. Tambahkan parameter
   `saring_nol: bool = False` di `info_pemegang()` dan panggil dengan `True`
   HANYA dari jalur notif — default `False` menjaga gerbang beli (`ar_min_holder`)
   berperilaku persis seperti sebelumnya.

## 4. Tanda "DEV NGERI" wajib dihitung di SATU PENUTUP yang dilewati semua jalur

Permintaan operator: kalau SATU pemegang pegang ≥80% → tandai **DEV NGERI**.
Jebakannya: kalau penghitungan tanda ditulis di ujung fungsi, jalur yang
`return` lebih awal (on-chain/Jupiter) MELEWATINYA — bukti live: koin `HEDGE`
`top1 100.0%` tapi baris 🚨 tidak muncul.

Pola benar: satu helper `_tutup(out)` yang menghitung ambang (`layak_top1_ngeri_pct`,
bawaan 80) dan dipakai di SEMUA `return` — `return self._tutup(out)`.

## 5. Sumber cadangan (urut) & alat uji

Rantai cadangan info pemegang: **on-chain** (`getProgramAccounts`, dua program:
SPL klasik + Token-2022, kurva dibuang, nol disaring) → **Jupiter**
(`lite-api.jup.ag/tokens/v2/search`: `holderCount` + `topHoldersPercentage`) →
**indeks publik** (RugCheck `/v1/tokens/{mint}/report`: `totalHolders` +
`topHolders[].pct`). Tanpa cadangan, RPC gratis yang menolak GPA membuat baris
pemegang kosong terus.

Alat uji (semua di `tools/`):
- `uji_info_koin.py` — kandidat nyata dari index.db → gerbang asli → cetak
  `[DEV]`/`[HOLD]` per koin (termasuk sumber & waktu).
- `uji_ngeri_pemegang.py` — 4 kasus batas OFFLINE (85% & 80% → NGERI,
  79,9% & 40% → aman, kosong → "belum kebaca") + data nyata; 4/4 LULUS.
- `uji_pesan_layak.py` — merender pesan ASLI pakai pengirim palsu (tidak
  mengirim ke Telegram) supaya operator melihat bentuk akhirnya lebih dulu.
- `cek_pemegang.py <mint>` — bongkar pemegang mentah (owner offset 32, saldo
  offset 64) untuk membuktikan kurva/nol sebelum menyalahkan rumus.

Pitfall alat: `base64` Python tidak punya `b58encode` — pakai
`solders.pubkey.Pubkey.from_bytes` untuk mengubah owner 32 byte jadi alamat.
Heredoc panjang diblok penjaga lifecycle — tulis alat ke berkas `tools/*.py`
lalu jalankan sebagai file.
