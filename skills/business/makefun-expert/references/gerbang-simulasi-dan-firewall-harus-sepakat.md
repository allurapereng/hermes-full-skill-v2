# Gerbang: simulasi dan firewall harus sepakat

## Gerbang: simulasi dan firewall harus sepakat

Dua alat ini penjaga yang sama; kalau keduanya berbeda pendapat, yang lemah yang dipakai.

- **`0` bukan "kosong".** `x.get("check_fail") or 1` membuat entri sehat (`check_fail = 0`) diblokir semua.
  Pakai `x.get("check_fail", default)` atau cek `is None`; nilai nol yang sah jangan pernah jatuh ke default.
  Pola ini menular ke skrip penjadwal/antrean (pemeriksa `check_fail`, kounter sisa) dan gejalanya senyap —
  log menulis `dilewati: check_fail=0`. Sebelum mempercayai laporan "entri dilewati/diblokir", grep seluruh
  pipeline untuk `or 1` / `or 0` dan ganti dengan perbandingan eksplisit.
- **Pelanggaran keras harus menimpa skor.** Simulator yang hanya menjumlahkan poin bisa meloloskan entri
  bercacat (78 "LULUS" untuk entri `check_fail=2` + judul brief). Tentukan daftar pelanggaran keras
  (`check_fail>0`, judul = judul brief, bundle tidak sah, kuota habis) dan set vonis `BLOKIR` + skor ≤40
  sebelum skor dihitung.
- **Firewall dipanggil di jalur kirim, bukan disarankan.** `submit_antrean.py` menjalankan `firewall` sebelum
  `submit`; exit ≠ 0 = entri tidak dikirim. Menaruhnya di dokumen saja berarti ia tidak pernah menahan apa pun.

### Auto-repair tidak boleh menghidupkan yang sengaja dimatikan

Mesin yang memulihkan "entri hilang" dari log akan **mengembalikan bounty yang sengaja dibuang** (mis. menaikkan
mini $5 ke cadangan agar kuota dipakai bounty besar). Detektor pemulihan wajib menyaring dengan kebijakan, bukan
hanya selisih log: berkas arsip/cadangan, ambang hadiah, dan pola slug yang memang kelas murah. Tanpa itu, satu
siklus repair bisa membengkakkan antrean 2 → 16 dan membakar kuota.

**Penjaga auto-restart ada DUA, bukan satu.** `self_repair.py` (daftar `PIPELINE`) dan `/root/ladang/jaga_mesin.py`
(daftar `MESIN`) sama-sama menghidupkan `mf-antre` dalam hitungan menit setelah dimatikan; mematikan salah satu saja
membuat pengiriman bangkit lagi di belakang kita. Saat menahan pengiriman: matikan keduanya, pasang penanda
`/root/makefun/TAHAN-MF-ANTRE`, dan pastikan kedua skrip menghormati penanda itu sebelum mempercayai status `stopped`.

