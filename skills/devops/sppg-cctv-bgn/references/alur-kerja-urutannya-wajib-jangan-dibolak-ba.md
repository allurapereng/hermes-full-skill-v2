# Alur kerja (urutannya wajib, jangan dibolak-balik)

## Alur kerja (urutannya wajib, jangan dibolak-balik)

1. **Prasyarat 9 poin** (foto/screenshot bukti dikirim ke tim BGN SEBELUM jadwal instalasi): CCTV & NVR/DVR
   aktif merekam · Mini PC Ubuntu (minimal 24.04 LTS) memenuhi spesifikasi · kabel LAN dari Mini PC ke
   NVR/Switch · internet stabil (`ping -c 4 google.com`) · IP lokal NVR tercatat · kredensial NVR berfungsi
   (JANGAN kirim di chat umum) · monitor/keyboard/mouse/HDMI · kelistrikan & kerapian kabel · ID + email
   Kepala SPPG sesuai pendaftaran SIPHR.
2. **Tambahkan Mini PC sebagai gateway** bila SPPG sudah punya NVR/DVR aktif — NVR lama tidak diganti.
3. **Tahap 2 — Setup VPN (WAJIB hijau sebelum lanjut ke agen).** Perintah pemasangan diambil dari dashboard:
   buka Tahap 2 lalu klik tombol **[Salin]** — yang tersalin adalah perintah resmi yang memanggil skrip
   pemasangan dari `vpn-cctv.bgn.go.id/setup-linux`. **Selalu pakai tombol Salin itu; jangan mengetik ulang
   perintahnya.** Kalau perintah pertama gagal (mis. `curl` tidak tersedia di Mini PC), dashboard menyediakan
   perintah alternatif (memakai `wget`) lewat tombol [Salin] berikutnya — tekan [Expand/Collapse] untuk
   membukanya. Tempel di Terminal, masukkan password admin Ubuntu saat diminta (karakter tidak tampil).
   Skrip menanyakan **Site ID (ID SPPG)** + **email Kepala SPPG**, lalu memasang Tailscale + sertifikat
   koordinasi. Sukses ditandai: `Tailscale lokal siap (10.128.0.x)` · `Site terikat. Enrollment ditutup.` · `Selesai.`
4. **Verifikasi VPN 3 cek**: `ip a` (muncul `tailscale0`) → `tailscale status` (online + IP VPN 100.x/10.128.x,
   terlihat `bgn-pusat-server`) → `ping -c 4 10.128.0.3` (0% loss).
5. **Tahap 3 — Instalasi Agen**: login SSO → sidebar **Pengaturan → Profil** → panel kanan **Instalasi agen** →
   pastikan **SPPG ID** benar → **[Buat & salin perintah]** → tempel di Terminal Mini PC.
   Cara kedua: expand **"Cara lain: unduh script"** → **[Unduh script]** → jalankan berkas `install-<kode_sppg>.sh`
   dari folder Downloads sebagai administrator (skrip meminta password admin).
6. **Tahap 4** verifikasi koneksi · **Tahap 5** konfigurasi channel kamera (scan NVR; bila kamera tak terdeteksi,
   masukkan IP kamera manual — pastikan satu segmen dengan Mini PC) · **Tahap 6** pemantauan.
7. **BAST**: 8 poin verifikasi tercentang + atribut wajib (ID SPPG, serial Mini PC, jumlah kamera terpasang,
   IP lokal NVR, IP VPN Tailscale, lampiran ceklis) + tanda tangan teknisi & Kepala SPPG.

