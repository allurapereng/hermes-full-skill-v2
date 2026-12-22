# "Site ID sudah terdaftar" saat instal ulang di Mini PC yang SAMA

## "Site ID sudah terdaftar" saat instal ulang di Mini PC yang SAMA

Gejalanya: Mini PC direset → instal Ubuntu lagi → jalankan skrip VPN → setelah mengisi Site ID +
email Kepala SPPG, sistem menolak karena **sudah terdaftar**.

Artinya: **Site ID sudah terikat pada node yang pernah enroll** (perilaku normal: `Site terikat.
Enrollment ditutup.`). Reinstall Ubuntu **menghapus identitas lokal** (`/var/lib/tailscale/`), tapi
ikatan di server BGN tetap ada. Instal ulang berulang hanya menambah baris perangkat (contoh nyata:
`sppg-pulokarto` Offline + `sppg-polokarto` Terhubung) dan tak akan pernah menyelesaikan ikatan itu.

**Branch penentu — jalankan `tailscale status` di Mini PC:**

| Hasil | Arti | Tindakan |
|---|---|---|
| online, IP 100.x/10.128.x, `ping -c 4 10.128.0.3` 0% loss | tunnel SUDAH aktif; pesan "sudah terdaftar" itu wajar (site memang sudah terikat) | **jangan install ulang lagi**; lanjut Tahap 3 (instalasi agen) — token agen dibuat sendiri dari dashboard |
| `Logged out` / `NeedsLogin` | identitas lokal hilang, ikatan masih menunjuk node mati | pulihkan state bila ada backup (`/var/lib/tailscale/`); kalau tidak ada → **hanya BGN** yang bisa melepas ikatan / menerbitkan auth key baru |

Yang penting dipisahkan: **token agen** = self-service (dashboard → Instalasi agen → Buat & salin
perintah baru), **enrollment VPN** = tidak bisa di-reset sendiri.

Sebelum minta bantuan BGN, siapkan: SPPG ID, hostname benar, hasil `tailscale status`, dan sebutkan
perangkat duplikat yang minta dihapus. Sisipkan permintaan: *"lepas ikatan enrollment Site ID ini agar
Mini PC yang baru diinstal bisa mendaftar ulang, atau terbitkan auth key baru untuk hostname ini"*.

