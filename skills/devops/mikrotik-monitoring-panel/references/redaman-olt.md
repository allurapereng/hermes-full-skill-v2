# Membaca redaman (optical RX) pelanggan FTTH dari panel

Kalkulator `/ffth` hanya menghitung perkiraan. Angka sebenarnya diukur di **ONT**, dan ONT hampir selalu
bridge tanpa IP manajemen — jadi **tidak bisa dibaca dari router klien**. Pertanyaan "bisa cek redaman ke semua
router klien?" dijawab: bukan dari router klien, melainkan dari satu titik di sisi operator.

## Tiga jalur, urut prioritas

| jalur | kapan dipakai | biaya |
|---|---|---|
| **OLT** | selalu, kalau ada akses | satu koneksi untuk semua pelanggan |
| IP manajemen ONT | ONT diberi IP reachable + kredensial seragam | satu request per pelanggan (lambat) |
| router klien ber-SFP | pelanggan yang routernya ada SFP & bisa dihubungi | kasus khusus |

Perintah baca per vendor (semua read-only):
```
Huawei MA5600T/MA5800 : display ont optical-info <frame> <slot> <port> all
ZTE C300/C320         : show pon onu optical-info   (atau: show pon power attenuation)
Fiberhome AN5516      : show ont optical-info
Raisecom              : show onu optical-info
```

## Syarat yang WAJIB dikumpulkan sebelum menulis parser

```
merek + tipe OLT          perintah & bentuk keluaran berbeda tiap vendor
IP manajemen + port       SSH 22 / telnet 23
kredensial READ-ONLY      user yang hanya boleh display/show, bukan admin penuh
jalur dari VPS ke OLT     VPS umumnya tidak punya rute ke 192.168.x. Pilihan: CCR sebagai jump
                          (VPS → CCR → OLT), WireGuard/L2TP ke CCR, atau jalankan pembaca di sisi CCR.
                          Router tanpa IP publik: jalur masuk = tunnel yang sama dengan panel
peta ONU ↔ pelanggan      termurah: deskripsi ONU = username PPPoE. Kalau tidak, minta export
                          (port PON, SN, nama) sebelum tabel bisa dipetakan otomatis
```

Tanpa lima hal ini, jangan bangun panel yang tampak jalan: parser tanpa contoh keluaran asli akan menghasilkan
angka karangan, dan angka redaman yang salah membuat operator mengganti kabel/ONT yang sebenarnya sehat.

## Pola kerja

1. Wizard di VPS: `setup_olt.py` menanyakan merek/IP/port/user/sandi lewat `getpass`, menguji koneksi +
   satu perintah `display`, lalu menyimpan `data/olt.json` (0600). Operator yang mengetik sandi — tidak lewat chat.
2. Uji **satu** pelanggan: bandingkan angka OLT dengan bacaan manual di ONT-nya. Selisih >1 dB = parameter
   kalibrasi atau port PON salah; jangan lanjut ke semua pelanggan.
3. Baru sapu semua: cache 10 menit, satu koneksi per siklus, timeout pendek, dan lewati pelanggan yang
   ONT-nya tidak ada di daftar (jangan isi 0 sebagai "bagus").
4. Tampilan memakai skala 5 kelas yang sama dengan kalkulator supaya warna konsisten:
   `> −8` TERLALU KUAT · `−8…−14` BAGUS · `−14…−24` MASIH BAIK · `−24…−30` HARUS DIPERBAIKI · `≤ −30` TIDAK LAYAK.
5. Riwayat `data/redaman-log-YYYY-MM-DD.csv` (satu baris per pelanggan per jam) — ini bukti saat pelanggan
   mengeluh "internet lambat" padahal sesi PPPoE-nya normal.
6. Alert Telegram hanya untuk pelanggan `≤ −27 dBm` dua kali berturut-turut, anti-spam 6 jam per pelanggan.

## Jebakan

- **Jangan anggap redaman di SFP router = redaman pelanggan.** Itu daya di sisi router/OLT, bukan di ONT rumah.
- Nilai `0` atau `--` dari OLT berarti ONT tidak terdaftar/offline, bukan redaman sempurna. Bedakan tiga keadaan:
  terbaca, ONT hilang, perintah gagal.
- OLT produksi: hanya `display`/`show`. Satu perintah konfigurasi yang salah di OLT memutus semua pelanggan
  di port itu — tidak ada undo.
- Jangan menjanjikan pembacaan "real-time": siklus OLT biasanya 5–15 menit; tulis jam pembacaan di kartu.
