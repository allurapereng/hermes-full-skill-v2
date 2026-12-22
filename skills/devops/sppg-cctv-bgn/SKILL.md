---
name: sppg-cctv-bgn
description: 'Use when pasang atau perbaiki CCTV SPPG untuk SIPGN.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, cctv, sppg, bgn, tailscale, sipgn]
triggers:
  - CCTV SPPG
  - SIPGN BGN
  - mini PC gateway CCTV
  - tailscale SPPG
  - kamera dapur MBG
dependencies:
  - tailscale
  - onvif-agent
  - mini-pc
metadata:
  hermes:
    category: devops
---

# Integrasi CCTV SPPG — Badan Gizi Nasional (BGN)

Pelanggan: dapur SPPG program Makan Bergizi Gratis. Gateway Mini PC menghubungkan NVR/kamera ke
dashboard pusat **SIPGN** (`https://cctv-sipgn.bgn.go.id`, login SSO BGN) lewat VPN. Aturan teknis
berasal dari panduan Pusdatin BGN; versi yang beredar di lapangan adalah "Panduan CCTV SPPG" v4.0.0,
tetapi sosialisasi Des 2026 merujuk **Juknis Draf Rev1 (4 Nov 2026)** — ketentuan bisa berubah, ikuti
versi final Pusdatin.

## When to use

- Memasang, mengulang-instal, atau memperbaiki Mini PC gateway CCTV unit SPPG.
- Kendala enrollment VPN, token agen "sudah terdaftar", atau status tahapan 1–6 di dashboard.
- Menyiapkan bukti kesiapan/BAST atau melapor ke helpdesk BGN.
- Memeriksa kesesuaian spesifikasi (jumlah kamera, retensi rekaman, bandwidth) sebelum instalasi.

Bukan untuk: mengelola router/MikroTik umum (`mikrotik-netops`), VPN pribadi Tailscale di luar konteks
BGN (`tailscale`), atau instalasi listrik/kamera non-SPPG. Semua perubahan di sisi server BGN adalah
ranah helpdesk, bukan tindakan Anda.

## Langkah kerja

1. Cek spesifikasi minimum Juknis: **minimal 10 kamera** di area kritis, **NVR/DVR merekam ≥30 hari**,
   **Mini PC** penghubung, **internet ≥50 Mbps upload=download (1:1)**, semua terhubung ke SIPGN.
   Perangkat dan biaya ditanggung Yayasan/Mitra.
2. Urutan diagnosis wajib: `ip a` → `tailscale status` → `ping 10.128.0.3`; jangan menyimpulkan dari
   satu ping.
3. Perbaiki VPN dulu: login/enrollment, state node, rute. Baru lanjut ke layanan agen
   (`systemctl status onvif-agent`) dan Tahap 5 di dashboard.
4. Setelah VPN sukses, **backup `/var/lib/tailscale/`** dan catat Site ID + IP VPN. Itu identitas
   Mini PC; tanpa itu enroll ulang tidak bisa sendiri.
5. Bila Mini PC direset tetapi state lama masih ada: salin state kembali, restart layanan Tailscale
   dari akun administrator, node kembali dengan identitas lama tanpa enrollment ulang.
6. Bila state hilang/Mini PC diganti: minta BGN reset/unbind Site ID atau auth key baru. Format pesan
   ada di `references/eskalasi-dan-troubleshooting.md`.
7. Verifikasi: node + IP VPN terlihat, dashboard menampilkan tahapan benar, kamera terdeteksi, dan
   rekaman tersimpan. Catat bukti (screenshot, `tailscale status`, waktu).

## Diagnosa cepat

```bash
ip a
tailscale status
ping -c 3 10.128.0.3
systemctl status onvif-agent --no-pager
sudo tar czf /root/tailscale-state-$(date +%F).tgz /var/lib/tailscale/
```

| Gejala | Periksa / lakukan |
|---|---|
| `tailscale status` = Logged out/NeedsLogin | identitas lokal hilang → pulihkan state atau minta BGN |
| Node + IP VPN ada, CCTV tetap offline | VPN sehat → cek `onvif-agent`, lanjut Tahap 5 |
| Installer menolak "sudah terdaftar" | token agen → buat token baru di dashboard; VPN → minta unbind |
| Kamera tidak terdeteksi saat scan | IP & kredensial NVR, satu segmen dengan Mini PC, curigai **Client Isolation** (Fiberhome IndiHome) → minta teknisi |
| `ping` ke IP NVR gagal | cek metode penyambungan (1 langsung / 2 switch lokal / 3 port LAN kedua) dan kabel |
| Tunnel dulu jalan lalu mati | kunci node Tailscale kedaluwarsa (umumnya 180 hari) → perpanjang lewat BGN |

## Edge case (pitfalls)

- **Reset Mini PC**: jangan langsung minta Site ID baru; periksa apakah `/var/lib/tailscale/` masih
  ada. Menghapus identitas lama membuat antrean helpdesk lebih panjang.
- **Hostname bukan FQDN**: nama perangkat di dashboard memakai hostname Mini PC; jangan mengganti
  sebelum koordinasi.
- **Nama host tidak resolve** (mis. `argus-core-sipgn.bgn.go.id`): cek DNS/VPN; jangan mengubah
  `/etc/hosts` sebagai solusi permanen.
- **Dua profil/perangkat lama**: minta BGN bersihkan duplikat; jangan menumpuk pendaftaran.
- **Client isolation** tidak bisa diatasi dari Mini PC; itu setelan router ISP.
- **Bandwidth**: 10 kamera + upload 1:1; link 50 Mbps yang hanya 10 Mbps upload tidak akan lolos.
- **Retensi 30 hari** harus di NVR, bukan di cloud; cek kapasitas disk NVR sebelum serah terima.

## Guardrail

- Jangan mengubah apa pun di server BGN/pusat; eskalasi lewat kanal resmi.
- Jangan menaikkan tunnel tambahan dengan `AllowedIPs` yang mencaplok `10.0.0.0/8` pada host yang
  punya rute `10.x` lain — rute diambil alih dan jalur lain (VLAN/MikroTik) putus. Cek
  `ip route get <ip-tujuan>` dulu.
- Jangan menyalin perintah/token antar unit SPPG; jangan mengetik token ke chat.
- Rekaman berisi data pribadi → patuhi UU No. 27/2022 (Pelindungan Data Pribadi); jangan membagikan
  klip di luar keperluan operasional.
- Jangan menjanjikan tanggal integrasi melebihi target resmi (target BGN: awal 2027; pilot ±70 dapur
  pada Okt 2026).

## Kriteria selesai

- [ ] Node VPN terdaftar, IP terlihat, dan `ping 10.128.0.3` berhasil.
- [ ] Dashboard menunjukkan tahapan yang benar; kamera terdeteksi dan tampil.
- [ ] Rekaman ≥30 hari dan bandwidth ≥50 Mbps simetris terverifikasi.
- [ ] State Tailscale dibackup dan Site ID tercatat; bukti kesiapan diserahkan.

## Sumber

- https://jagonyacctv.com/cctv-sppg (target awal 2027, ±70 SPPG pilot Okt 2026, perangkat diadakan mitra)
- https://www.vistarateknologi.com/blog/cctv-sppg-terpusat-bgn (ringkasan Juknis Rev1: 10 kamera, 30 hari, 50 Mbps, SIPGN, UU PDP)
- https://tatagizi.id/regulasi/keputusan-kepala-bgn-63573-2026 (Kepka BGN 63573/2026 — halaman berbayar, tidak diekstrak)
- Dokumen lokal: `/root/CCTV-SPPG.txt` (hasil ekstraksi panduan Pusdatin v4.0.0)

## Referensi

- `references/eskalasi-dan-troubleshooting.md`, `references/alur-kerja-urutannya-wajib-jangan-dibolak-ba.md`
- `references/site-id-sudah-terdaftar-saat-instal-ulang-di.md`
- `references/tailscale-ping-ip-pusat-no-matching-peer-nod.md`
