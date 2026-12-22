---
name: ot-ics
description: "Use when assessing OT/ICS networks and controllers."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, ot, ics, scada, modbus, purdue]
triggers:
  - "assessment keamanan jaringan OT/SCADA"
  - "audit ijin Modbus / S7 terbuka"
  - "petakan aset PLC dan zona Purdue"
dependencies: [wireshark, tshark, nmap, binwalk]
metadata:
  hermes:
    category: security
    tags: [ot, ics, scada, industrial]
    related_skills: [protocol-reverse, hardware-security, threat-hunting]
---

# OT / ICS Security

Keamanan Operational Technology berbeda karena **keselamatan fisik lebih dulu daripada visibility**.
Satu perintah tulis yang salah bisa menghentikan proses atau membahayakan orang. Karena itu urutan
kerjanya: izin → pahami proses → passive → read-only → baru (bila diizinkan) aktif terbatas.

## When to use

- Ada penilaian keamanan OT/SCADA/DCS berizin (pabrik, utilitas, gedung, laboratorium).
- Perlu memetakan aset industri, protokol yang terbuka (Modbus/DNP3/S7/EtherNet-IP), dan zona Purdue.
- Ada kekhawatiran segmentasi IT/OT, HMI/engineering workstation, atau riwayat patch controller.
- Bukan untuk: memindai jaringan IT biasa (pakai `attack-chain`); reverse firmware secara mendalam
  (pakai `hardware-security`); exploit PLC di lapangan (asumsi otorisasi SOUL N4); audit web perusahaan.

## Pagar & batas

- **Default passive-first.** Trafik dari SPAN/mirror, bukan pemindaian.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan pernah mengirim functional code tulis (Modbus FC5/6/15/16, atau broadcast FC0) sebagai uji.
- Jangan memindai dengan rate tinggi; satu paket salah bisa memicu alarm proses atau mengganggu
  kontroler tua.
- Selalu ada kontak proses/otomasi yang berdiri di dekat lapangan saat pengujian aktif.
- Hentikan dan lapor segera bila ada anomali proses, alarm, atau perangkat tidak merespons.

## Langkah kerja

1. **Kunci izin dan keselamatan.** Tulis site, segmen, protokol, apakah scan aktif atau tulis
   register diizinkan (default: tidak), jendela pemeliharaan, kontak darurat, dan rollback.
2. **Pahami proses.** Tanyakan apa yang dikendalikan (pompa, katup, relai), apa dampak berhentinya,
   dan apakah ada Safety Instrumented System (SIS) yang harus dihindari.
3. **Petakan zona.** Gambar Purdue L0–L5 (L0 proses, L1 kontrol dasar, L2 supervisory, L3 operasi
   situs, L4 enterprise, L5 eksternal; DMZ biasanya di antara L3/L4). Tandai jalur lintas zona.
4. **Inventaris pasif.** Dari mirror: `tshark`/Wireshark dengan dissector industri; catat pasangan
   komunikasi, protokol, dan periode polling. Tanpa mirror, minta daftar aset dari tim OT.
5. **Baca konfigurasi offline.** Ekspor project TIA Portal/RSLogix/Unity dan audit aturan firewall
   serta akun. Ini tidak menyentuh proses.
6. **Verifikasi read-only (bila diizinkan).** Modbus: FC1/2/3/4 hanya baca. Catat nilai, jangan
   menulis. Nmap `modbus-discover` hanya bila scan aktif diizinkan dan rate dibatasi.
7. **Nilai paparan.** Protokol tanpa autentikasi (Modbus/TCP tidak punya auth bawaan), default
   kredensial HMI, jalur dari IT ke L2, dan versi firmware → CVE. Jangan menebak versi dari port.
8. **Laporkan dengan dampak proses.** Setiap temuan menyebut: aset, zona, akses yang dibutuhkan,
   dampak fisik/proses, dan mitigasi yang tidak mengganggu produksi.

## Contoh

```bash
# 1) Dari mirror: fungsi Modbus yang terlihat (read-only, tanpa mengirim paket)
tshark -r ot-mirror.pcapng -Y modbus -T fields -e ip.src -e ip.dst -e modbus.func_code \
  | sort | uniq -c | sort -nr | head

# 2) Sesi TCP dan volume (melihat pola polling)
tshark -r ot-mirror.pcapng -q -z conv,tcp | head -30

# 3) Identifikasi perangkat Modbus — HANYA bila scan aktif diizinkan
nmap -Pn -p 502 --script modbus-discover <plc-ip>

# 4) Cek firmware offline tanpa menyentuh controller
binwalk -e firmware.bin
strings -a firmware.bin | grep -Ei 'version|model|build' | head
```

```text
Modbus function code (spec):
baca  : 0x01 Read Coils, 0x02 Read Discrete Inputs, 0x03 Read Holding Registers,
        0x04 Read Input Registers
tulis : 0x05 Write Single Coil, 0x06 Write Single Register,
        0x0F Write Multiple Coils, 0x10 Write Multiple Registers  → wajib snapshot/backup dulu lalu jalankan (SOUL N4)
```

## Edge case

- **Modbus RTU di atas TCP/serial:** frame tanpa MBAP header; dissector bisa salah parse.
  Periksa apakah ada gateway serial.
- **Broadcast (unit id 0):** perintah tulis broadcast mengenai semua perangkat; jangan pernah dipakai.
- **Controller lama:** rentan crash oleh koneksi beruntun; batasi koneksi dan rate.
- **SIS terpisah:** jangan memindai segmen SIS; ini bukan target pengujian biasa.
- **NAT/gateway:** satu IP bisa mewakili banyak PLC di belakang gateway; inventaris harus menyebut.
- **Firmware terenkripsi/tertutup:** jangan klaim CVE tanpa versi yang terverifikasi.
- **Energi/waktu:** waktu respons bisa memengaruhi loop kontrol; jadwalkan di luar jam sibuk.
- **Protokol lain:** DNP3 (20000), S7comm (102), EtherNet/IP (44818) punya aturan sendiri; jangan
  perlakukan seperti HTTP.

## Kriteria selesai

- [ ] Izin, larangan tulis, jendela waktu, dan kontak darurat tercatat.
- [ ] Zona Purdue dan jalur lintas zona terdokumentasi.
- [ ] Tidak ada paket tulis yang dikirim; semua bukti berasal dari mirror/baca.
- [ ] Temuan menyebut aset, akses yang dibutuhkan, dan dampak keselamatan/proses.
- [ ] Rekomendasi dapat diterapkan tanpa menghentikan produksi (atau menyebut kebutuhan jendela).

## Sumber

- NIST SP 800-82 Rev. 3 — Guide to Operational Technology (OT) Security:
  https://csrc.nist.gov/pubs/sp/800/82/r3/final (dibuka 2026-12-21) — panduan keamanan OT, September 2023.
- MITRE ATT&CK for ICS — Techniques: https://attack.mitre.org/techniques/ics/ (dibuka 2026-12-21) —
  78 technique dan 26 sub-technique (contoh T0800 Activate Firmware Update Mode, T0878 Alarm Suppression).
- Modbus Application Protocol Specification:
  https://modbus.org/file/secure/modbusprotocolspecification.pdf (dicari; PDF tidak diekstrak) —
  daftar function code baca/tulis.
- Checklist keselamatan: `references/ot-safe-assessment.md`.
