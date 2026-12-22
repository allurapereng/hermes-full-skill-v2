---
name: hardware-security
description: "Use when probing UART, JTAG, SWD or SPI flash."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, hardware, embedded, uart, jtag, swd, spi-flash]
triggers:
  - "cari debug port uart jtag"
  - "baca flash spi / dump firmware"
  - "hardware hacking perangkat"
dependencies: [picocom, openocd, flashrom, binwalk, sigrok-cli]
metadata:
  hermes:
    category: security
    tags: [hardware, embedded, debug-interface]
    related_skills: [ot-ics, wifi-wireless, hx-m-reverse-suite]
---

# Hardware / Embedded Interface Security

Menemukan dan memanfaatkan antarmuka debug perangkat yang berizin: UART, JTAG/SWD, I2C/SPI, lalu
mengekstrak flash dan menyerahkan image ke analisis firmware. Prinsip: non-destruktif dulu, ukur
sebelum menyambung, catat setiap langkah.

## When to use

- Perangkat ada di tangan dan scope mengizinkan pembongkaran fisik (perangkat milik sendiri/klien).
- Butuh console boot (U-Boot) untuk melihat versi, environment, atau masuk ke shell pemulihan.
- Perlu dump SPI flash untuk analisis firmware, kunci, atau verifikasi secure boot.
- Bukan untuk: menyadap perangkat milik pihak lain; mengirim sinyal RF (pakai `radio-sdr`); audit
  jaringan OT produksi (pakai `ot-ics`); melakukan fault injection/side-channel tanpa lab dan izin khusus.

## Pagar & batas

- **Izin fisik tertulis.** Catat pemilik, serial, dan kondisi awal; foto sebelum membongkar.
- ESD: gelang/alas antistatis, matikan daya sebelum menyentuh. Cek tegangan logika (1.8/2.5/3.3/5V)
  sebelum menyambung adapter — salah level bisa merusak SoC.
- Default read-only: jangan menulis ulang flash, jangan `saveenv`, jangan hapus partisi, sampai dump
  tersimpan dan di-hash.
- Perangkat medis, otomotif, atau yang sedang dipakai produksi: berhenti dan eskalasi; jangan "coba-coba".

## Langkah kerja

1. **Identifikasi papan.** Foto, catat nomor model/versi PCB, cari silkscreen UART/JTAG/TX/RX/GND/TCK/TMS.
   Cari datasheet SoC untuk lokasi pin debug dan level tegangan.
2. **Temukan pad debug.** Multimeter mode kontinuitas: GND (kapasitor/ground plane), VCC. UART: cari
   baud dengan logic analyzer + decoder UART (sigrok/PulseView, opsi `baudrate`, `num_data_bits`, parity).
   JTAG: identifikasi pin TCK/TMS/TDI/TDO/TEST; JTAGulator atau brute-force pinout hati-hati.
3. **UART console.** `ls /dev/ttyUSB*`, lalu sambungkan RX adapter ke TX target (dan GND) — jangan
   sambungkan VCC bila target sudah bertenaga. Baca log boot; catat baud dan bootloader.
   Coba interrupt autoboot (Spasi/ESC saat 1-2 detik pertama) hanya bila diizinkan.
4. **JTAG/SWD.** `openocd -f interface/<adapter>.cfg -f target/<chip>.cfg -c "init; dap info; shutdown"`
   atau enumerasi IDCODE dengan JTAGulator. Bila `dap info` gagal, cek apakah debug dimatikan (eFuse,
   secure boot) — itu temuan, bukan alasan memaksa.
5. **SPI flash.** Identifikasi chip (marking), sambungkan clip SOIC-8 ke CH341A/programmer. Baca:
   `flashrom -p ch341a_spi -r dump.bin`. Bandingkan dua pembacaan (`sha256sum`) untuk memastikan stabil.
   Bila gagal, lepas chip (rework) — butuh keterampilan, dokumentasikan.
6. **Analisis awal.** `file dump.bin`, `binwalk -e dump.bin`, `strings -n 8 dump.bin | head`.
   Cari tabel partition, U-Boot env, sertifikat, kunci. Serahkan image ber-hash ke `hx-m-reverse-suite`
   atau `ghidra-reverse` untuk body lebih dalam.
7. **Tulis laporan**: cara menemukan port, pinout + level tegangan, output boot, hash image, isi yang
   berhasil dibaca, dan apa yang diblokir (secure boot, debug lock).

## Contoh

```bash
# UART console 115200 (read-only)
ls /dev/ttyUSB*
picocom -b 115200 /dev/ttyUSB0

# Dump + hash + ekstrak awal
sudo flashrom -p ch341a_spi -r dump.bin
sha256sum dump.bin
binwalk -e dump.bin
strings -n 8 dump.bin | grep -Ei "version|boot|image" | head

# JTAG/SWD enumerasi (adapter CMSIS-DAP)
openocd -f interface/cmsis-dap.cfg -f target/nrf52.cfg -c "init; dap info; shutdown"
```

## Edge case

- **Tegangan 1.8V:** adapter USB-TTL umumnya 3.3V; pakai level shifter. Sambung TX 1.8V ke RX 3.3V
  bisa merusak pin.
- **TX/RX tertukar:** jika hanya noise, tukar jalur; selalu sambungkan GND dulu.
- **Debug terkunci (eFuse/secure boot):** UART mati, JTAG IDCODE kosong. Laporkan sebagai kontrol
  keamanan yang berfungsi; jangan boros mencoba bypass di perangkat produksi.
- **Pembacaan SPI tidak stabil:** clip in-circuit sering terganggu; baca 2-3 kali, bandingkan hash,
  atau lepas chip. Jangan langsung percaya dump tunggal.
- **U-Boot autoboot cepat:** perlu akses ke `bootdelay`; kalau tidak bisa, coba jalur recovery/reset
  yang didokumentasikan produsen.
- **Pad BGA/underfill atau conformal coating:** sulit dan berisiko; dokumentasikan sebagai blocker.

## Kriteria selesai

- [ ] Foto/pinout dan level tegangan tercatat sebelum penyambungan.
- [ ] Port dan bukti akses (log boot / IDCODE / dump) tersedia.
- [ ] Image di-hash (SHA256) dan pembacaan konsisten (minimal 2x untuk flash).
- [ ] Tidak ada perubahan permanent pada perangkat (atau izin tertulis tercatat).
- [ ] Hasil diteruskan ke skill analisis firmware yang tepat; batasan dinyatakan jujur.

## Sumber

- HackTricks — Hardware Hacking: https://hacktricks.wiki/en/hardware-physical-access/hardware-hacking/index.html
  (dibuka 2026-12-21) — UART/JTAG/SWD, boundary scan, I2C/SPI, verifikasi level tegangan.
- sigrok — Protocol decoder UART: https://sigrok.org/wiki/Protocol_decoder:Uart (dibuka 2026-12-21) —
  opsi decoder baudrate/parity/stop bits untuk menemukan setelan console.
- Joe Grand (Black Hat Asia 2014) — Discovering Debug Interfaces (JTAGulator):
  https://blackhat.com/docs/asia-14/materials/Grand/Asia-14-Grand-Discovering-Debug-Interfaces-With-The-JTAGulator.pdf
  (dicari 2026-12-21).
- Rapid7 — Introduction to Embedded Hardware Hacking:
  https://www.rapid7.com/blog/post/2019/02/20/iot-security-introduction-to-embedded-hardware-hacking/
  (dicari 2026-12-21).
- Checklist internal: `references/debug-interface-triage.md`.
