# 4. Diagnosa cepat saat rugi

## 4. Diagnosa cepat saat rugi

| gejala | sebab paling sering |
|---|---|
| rugi jauh melebihi SL | presisi tick koin mikro / gap / SL tidak terpasang |
| SL kena terus (wick) | SL lebih kecil dari ATR → masuk noise |
| profit kecil lalu balik rugi | TP1 terlalu dekat, SL belum dipindah ke BE |
| sering benar arah tapi rugi | fee + spread menggerus (butuh WR di atas impas) |
| seluruh daftar sinyal kosong berhari-hari | regim volume tipis — lihat §5, bukan kerusakan filter |

### Hitung porsi tiap sebab keluar sebelum menyentuh apa pun

Bagi seluruh histori menurut field sebab keluar (`SL` / `TP` / `WAKTU` / `TRAIL` / `BE`) dan hitung **n, PnL, dan
jumlah menang** per sebab. Dua angka ini yang menentukan sisi mana yang salah, bukan WR total:

- **SL memakan >40% dari seluruh exit dan menang 0 kali** → stop berada DI DALAM noise; geometri yang salah, bukan
  analisa arah. Obatnya melebarkan SL (±40%: 1,0→1,4×ATR), bukan menambah filter entry. Bukti lapangan: 51 trade,
  SL 26× (51%) dengan 0 menang = −$226,64, sementara TP 2× = +$33,93 dan WAKTU 23× = +$167,59 (WR 74%).
- **TP kena <10% dari exit** → target di luar jangkauan; dekatkan TP (3,0→1,8×ATR), jangan menaikkan WR harapan.
- **WAKTU/time-stop justru kelompok paling untung** → mesin tidak butuh target jauh; yang dibutuhkan adalah
  RR yang bisa dicapai sebelum jam habis. Jangan hapus time-stop yang menghasilkan.

Ubah **satu pasang** (SL dan TP sekaligus karena keduanya menentukan RR) per putaran, lalu reset pembukuan dan ukur
ulang porsi exit pada 20 trade berikutnya — bukan pada seluruh histori lama yang dihasilkan aturan berbeda.

