# Menghapus perangkat/profil lama di sisi BGN (duplikat/typo nama)

## Menghapus perangkat/profil lama di sisi BGN (duplikat/typo nama)

Kartu **Perangkat** di dashboard hanya menampilkan nama, versi agen, waktu terakhir terlihat dan label
status (Offline/Terhubung). **Tidak ada ikon ⋮ / tempat sampah / tombol Hapus-Kelola-Setel-ulang** pada
baris perangkat — jadi entri perangkat **tidak bisa dihapus sendiri** dari dashboard; penghapusan node
ada di server koordinasi BGN dan itu ranah helpdesk.

Penyebab paling umum entri ganda: **hostname Mini PC berbeda antar instalasi** (contoh nyata:
`sppg-pulokarto` vs `sppg-polokarto` — beda satu huruf), atau instalasi lama yang sudah mati.

Yang boleh dilakukan dari sisi kita:
1. **Perbaiki identitas mesin** supaya hanya ada satu nama: `sudo hostnamectl set-hostname <nama-benar>`
   lalu restart layanan agen; jangan sampai dua Mini PC memakai nama yang mirip.
2. **Matikan yang lama** (kalau unitnya masih ada): `sudo systemctl disable --now onvif-agent` dan
   `sudo tailscale logout` — node jadi offline permanen, tapi barisnya tetap tampil sampai BGN menghapus.
3. **Backup identitas yang benar** (`/var/lib/tailscale/`) supaya reset tidak butuh enroll ulang.

Permintaan hapus dikirim ke helpdesk (kanal & format di `references/eskalasi-dan-troubleshooting.md`),
jelas menyebut: SPPG ID, **nama perangkat yang minta dihapus**, dan nama perangkat yang BENAR/aktif.

Jangan klik **[Buat & salin perintah]** dengan harapan menghapus perangkat: tombol itu **me-reset token
agen**, bukan menghapus entri perangkat. Screenshot kartu Perangkat aman dilampirkan ke helpdesk selama
panel token belum dibuka (token hanya muncul setelah tombol itu diklik).

