---
name: wifi-wireless
description: "Use when assessing Wi-Fi networks with written scope."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, wifi, wireless, wpa2, wpa3, wps, aircrack-ng]
triggers:
  - "audit keamanan wifi"
  - "capture handshake wpa2"
  - "uji wpa3 / pmkid"
dependencies: [aircrack-ng, hcxdumptool, hcxtools, hashcat, iw, tshark]
metadata:
  hermes:
    category: security
    tags: [wireless, wpa2, wpa3, assessment]
    related_skills: [radio-sdr, hardware-security, attack-chain]
---

# Wi-Fi / Wireless Security

Penilaian nirkabel berizin: reconnaissance terkunci ke satu SSID/BSSID, pengambilan material
autentikasi (4-way handshake atau PMKID), evaluasi kekuatan passphrase offline, dan review
isolasi serta keamanan portal. Selalu lebih dulu: izin tertulis dan daftar target.

## When to use

- Scope berizin menyebut SSID/BSSID tertentu (milik sendiri atau kontrak pentest yang jelas).
- Perlu membuktikan kebijakan passphrase lemah pada WPA2-PSK tanpa menyerang jaringan tetangga.
- Perlu memeriksa mode transisi WPA3/WPA2, PMF (`802.11w`), atau perangkat enterprise 802.1X.
- Bukan untuk: memindai jaringan di sekitar tanpa daftar target; menguji RF non-Wi-Fi (pakai `radio-sdr`);
  menembus captive portal milik pihak lain tanpa izin.

## Pagar & batas

- **Hanya target yang terdaftar** (BSSID, kanal, lokasi/waktu). Jangan memasukkan AP tetangga ke daftar.
- Deauthentication hanya ke klien yang ada di dalam scope (idealnya klien uji milik sendiri); mengirim
  deauth ke klien orang lain bisa memutus layanan dan melanggar hukum di banyak yurisdiksi.
- Peralatan dan antena mematuhi regulasi lokal: kekuatan pancar, kanal, larangan modifikasi.
- Jangan menyerang jaringan operasional/kritis; jadwalkan di luar jam sibuk bila harus aktif.
- Berkas bukti: redaksi MAC/SSID pelanggan sebelum dikirim keluar.

## Langkah kerja

1. **Cek kemampuan adapter.** `iw phy | grep -A2 "Supported interface modes"`; `iw list` untuk band/kanal.
   Tanpa mode `monitor`, tidak ada capture — laporkan sebagai keterbatasan dan minta adapter yang cocok.
2. **Masuk monitor mode, terkunci ke target.** `sudo airmon-ng start wlan0` lalu `sudo airodump-ng wlan0mon`
   untuk membaca BSSID/kanal, kemudian batasi: `--bssid <BSSID> -c <channel>` dan simpan `-w /tmp/cap`.
3. **Ambil bukti autentikasi.**
   - WPA2-PSK: tunggu `WPA handshake` muncul di header airodump setelah klien reconnect, atau deauth
     1-3 frame ke klien dalam scope untuk memicu reconnect.
   - PMKID: `hcxdumptool -i wlan0mon -o /tmp/pmkid.pcapng --enable_status=1` (pasif, tanpa deauth).
   - Konversi untuk hashcat: `hcxpcapngtool -o /tmp/hash.hc22000 /tmp/pmkid.pcapng`.
4. **Evaluasi offline.** `aircrack-ng /tmp/cap-01.cap -w wordlist.txt` atau
   `hashcat -m 22000 /tmp/hash.hc22000 wordlist.txt`. Catat waktu dan batas uji: lolos berarti temuan
   "passphrase lemah"; tidak lolos belum membuktikan kuat — laporkan apa adanya.
5. **WPA3 / transisi.** WPA3-only (SAE) tidak menghasilkan handshake yang bisa di-crack offline seperti
   PSK. Dragonblood menunjukkan downgrade ke WPA2 saat mode transisi, side-channel cache pada SAE, dan
   bug implementasi EAP-pwd yang memungkinkan penyerang menyamar sebagai user. Uji: apakah mode transisi
   aktif, apakah PMF diwajibkan, apakah frame deauth ditolak.
6. **Enterprise 802.1X.** Jangan menebak password. Periksa validasi sertifikat server pada klien, metode
   EAP yang diizinkan, dan apakah ada user enumeration dari pesan gagal.
7. **Kontrol non-kripto.** Periksa isolasi klien (AP isolation), WPS aktif, manajemen jarak jauh
   (HTTP/SNMP default), firmware, dan keamanan captive portal.
8. **Tulis laporan**: vektor, bukti (tanggal, BSSID, waktu, hash/pcap), dampak, perbaikan
   (PPSK/WPA3 tanpa transisi, PMF wajib, passphrase >=16 char acak, matikan WPS).

## Contoh

```bash
# 1) monitor + bidik satu BSSID pada kanal 36
sudo airmon-ng start wlan0
sudo airodump-ng wlan0mon --bssid AA:BB:CC:DD:EE:FF -c 36 -w /tmp/cap

# 2) PMKID pasif (tanpa deauth) lalu konversi
sudo hcxdumptool -i wlan0mon -o /tmp/pmkid.pcapng --enable_status=1
hcxpcapngtool -o /tmp/hash.hc22000 /tmp/pmkid.pcapng
hashcat -m 22000 /tmp/hash.hc22000 /usr/share/wordlists/rockyou.txt --potfile-path /tmp/wifi.pot

# 3) cek apakah PMF diwajibkan dari capture
tshark -r /tmp/cap-01.cap -Y "wlan.rsn.pmf" -c 2
```

## Edge case

- **WPA3-only / 6 GHz:** tidak ada PSK handshake untuk crack; temuan umumnya soal mode transisi, PMF,
  atau implementasi EAP-pwd — jangan laporkan "crack berhasil" tanpa bukti.
- **PMF (`802.11w`) wajib:** deauth ditolak; capture hanya bisa menunggu reconnect alami.
- **Kanal DFS (52-144):** AP bisa pindah kanal; monitor harus mengikuti `--band abg` atau event
  `CH_SWITCH` sebelum mengunci kanal.
- **Hidden SSID:** nama tidak tersembunyi sepenuhnya (probe/association), tapi kanal tetap harus dipastikan.
- **Klien tidur / tidak reconnect:** jangan memaksa deauth berulang-ulang; catat sebagai inconclusive.
- **Adapter dual-band murah:** hanya 2.4 GHz atau tidak mendukung monitor + injection — jangan
  menyimpulkan target aman dari kegagalan alat.

## Kriteria selesai

- [ ] BSSID, kanal, waktu, dan alat tercatat; capture/pcap tersimpan dan ber-hash.
- [ ] Setiap temuan punya bukti yang bisa diulang (perintah + output) dan dampak terukur.
- [ ] Tidak ada frame deauth ke target di luar scope; tidak ada scan jaringan tetangga.
- [ ] Rekomendasi spesifik (PMF wajib, WPS off, passphrase panjang, isolasi klien).
- [ ] Keterbatasan alat (adapter, band, waktu) dinyatakan jujur.

## Sumber

- Aircrack-ng — cracking WPA/WPA2 (hanya PSK): https://www.aircrack-ng.org/doku.php?id=cracking_wpa
  (dibuka 2026-12-21).
- Aircrack-ng — `airmon-ng`: https://aircrack-ng.org/doku.php?id=airmon-ng ; `airodump-ng`:
  https://www.aircrack-ng.org/doku.php?id=airodump-ng (dibuka 2026-12-21).
- Dragonblood (Mathy Vanhoef): https://wpa3.mathyvanhoef.com/ dan
  https://papers.mathyvanhoef.com/dragonblood.pdf (dibuka 2026-12-21) — downgrade mode transisi,
  side-channel cache, impersonasi EAP-pwd.
- hcxdumptool/hcxtools: https://github.com/ZerBea/hcxdumptool (dicari 2026-12-21; PMKID lewat
  `--enable_status`, konversi `hcxpcapngtool -o *.hc22000`).
- Aturan lab internal: `references/wireless-lab-rules.md`.
