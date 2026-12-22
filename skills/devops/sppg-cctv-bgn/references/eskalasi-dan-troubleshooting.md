# Eskalasi & troubleshooting — CCTV SPPG BGN

Kanal resmi BGN RI (dari panduan v4.0.0). Selalu ambil **foto pesan error di terminal** dan **foto jalur kabel
fisik** SEBELUM menghubungi kanal ini.

## Kanal 1 — WhatsApp resmi: 081110008008

1. Kirim pesan `Halo BGN` ke nomor tersebut (chatbot).
2. Pilih kategori layanan + sub-kategori kendala.
3. Ikuti seluruh instruksi troubleshooting mandiri dari chatbot.
4. Kalau belum selesai, pilih opsi **[Belum]** untuk langsung terhubung ke Agent Service Desk.

## Kanal 2 — Email helpdesk: saluran_integrasicctv@bgn.go.id

**Subjek WAJIB** (jangan diubah bentuknya):

```
[ID SPPG] - [Nama SPPG] - Integrasi CCTV
contoh: XCGHJIKL - SPPG COBA 1 - Integrasi CCTV
```

Isi pesan wajib memuat:

1. Identitas lokasi: ID SPPG · Nama SPPG · Alamat · No WA pelapor.
2. Rincian teknis: detail kendala · IP NVR lokal · IP VPN Mini PC.

Lampiran wajib:

1. Foto/screenshot terminal (pesan error, hasil ping, `tailscale status`).
2. Foto fisik jalur instalasi kabel jaringan & perangkat CCTV.

## Template pesan untuk kasus paling umum: enrollment/site sudah terdaftar

```
Kepada Helpdesk Integrasi CCTV BGN RI,

Saya [Nama], Kepala SPPG [Nama SPPG], ID SPPG [ID].
Kendala: instalasi Mini PC gateway (OS direset/diganti) tidak bisa mendaftar karena Site ID
masih terikat pada instalasi sebelumnya ("Site terikat. Enrollment ditutup.").
Permohonan: reset/unbind enrollment Site ID tersebut, atau penerbitan auth key baru.

Rincian teknis:
- IP NVR lokal     : [isi]
- IP VPN Mini PC   : [isi atau "belum terhubung"]
- tailscale status : [tempel]
- ping -c 4 10.128.0.3 : [tempel]
Lampiran: screenshot terminal + foto jalur kabel & perangkat CCTV.
```

## Enam tahapan dashboard (untuk membaca status tanpa menebak)

1. Prasyarat & data SPPG · 2. Setup VPN (Tailscale) · 3. Instalasi Agen · 4. Verifikasi koneksi VPN ·
5. Konfigurasi channel kamera · 6. Pemantauan/operasional. Tiap tahap hijau bila selesai; bar onboarding
menampilkan progres `n/6`.

## Gejala yang BUKAN masalah VPN (jangan salah lapis)

- Scanner kamera tidak menemukan perangkat sementara `tailscale status` sehat → masalah di IP/kredensial NVR
  atau **Client Isolation** di router lokal.
- `Pemindaian gagal`/`Offline` pada channel → periksa alamat IP, username, password NVR lewat tombol **[Atur]**,
  dan pastikan Mini PC + VPN aktif; minta teknisi memeriksa isolasi jaringan bila tidak ada IP terdeteksi.

## Pitfall operasional

- Token agen & perintah VPN: rahasia, sekali pakai, per-SPPG. Jangan pernah menempelkannya ke chat/screenshot.
- Jangan menjalankan installer VPN berkali-kali: setiap eksekusi mencoba enrollment lagi dan dapat menandai
  Site ID sebagai bermasalah di sisi pusat.
- Simpan hasil `tailscale status` + `ip a` + Site ID di berkas lokal setelah instalasi sukses — itulah "identitas"
  yang dipakai lagi kalau Mini PC harus dipulihkan.
