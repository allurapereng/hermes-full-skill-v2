## Nama perangkat di dashboard = hostname Mini PC (jaga hanya SATU ejaan)

Nama yang tampil di daftar **Perangkat** mengikuti **hostname** Mini PC saat instalasi. Typo hostname
menghasilkan entri tambahan yang tidak bisa dihapus sendiri. Kasus nyata satu unit:
`sppg-pulokarto` (Offline, sisa instalasi lama) vs `sppg-polokarto` (Terhubung).

Periksa hostname sekali: prompt terminal sudah menampilkannya (`sppg-polokarto@sppg-polokarto`), atau
`hostname` / `hostnamectl`. Kalau hostname saat ini **sama** dengan entri yang berstatus Terhubung,
mesin itu sudah benar — jangan ganti hostname lagi, cukup minta BGN menghapus entri lama.

Bukti DNS sehat (dipakai untuk memisahkan "DNS rusak" dari "nama salah"):
```bash
getent hosts google.com cctv-sipgn.bgn.go.id   # dua-duanya ter-resolve = DNS Mini PC SEHAT
```
Kalau dua nama itu resolve tetapi `argus-core-sipgn.bgn.go.id` tidak → masalahnya **namanya**, bukan jaringan.

