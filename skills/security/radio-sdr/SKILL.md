---
name: radio-sdr
description: "Use when capturing or analyzing RF signals with SDR."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, rf, sdr, gnuradio, urh, hardware]
triggers:
  - "rekam sinyal RF dengan RTL-SDR"
  - "analisis IQ capture dan demodulasi"
  - "uji pengendali RF jarak jauh"
dependencies: [gnuradio, rtl-sdr, inspectrum, urh]
metadata:
  hermes:
    category: security
    tags: [radio, sdr, rf, hardware]
    related_skills: [hardware-security, ot-ics, protocol-reverse]
---

# RF / SDR Security Research

Riset keamanan RF yang berizin: menangkap sinyal, mengidentifikasi modulasi dan protokol, lalu
menilai apakah ada kontrol yang bisa dipalsukan — **default hanya menerima (RX)**. Pengujian ini
dekat dengan perangkat fisik dan spektrum publik, jadi batas hukum dan keselamatan ditulis lebih dulu
daripada alat.

## When to use

- Ada target RF non-Wi-Fi (remote control, sensor, keyfob, telemetry) yang boleh diteliti.
- Ada capture IQ/`rtl_sdr` dan perlu tahu modulasi, preamble, atau struktur frame.
- Perlu menilai apakah sinyal pengendali dapat diputar ulang atau dipalsukan (di lab berizin).
- Bukan untuk: Wi-Fi (pakai `wifi-wireless`); pentest jaringan/IP (pakai `attack-chain`);
  reverse firmware perangkat (pakai `hardware-security`); sekadar menyetel radio untuk hobi
  tanpa tujuan keamanan.

## Pagar & batas

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
  room) atau dengan izin regulator; di banyak yurisdiksi memancarkan tanpa izin melanggar hukum
  (AS: Communications Act §301).
- Tetap di pita yang diizinkan; jangan pakai penguat/daya yang memicu gangguan.
- Jangan merekam suara/isi pribadi; capture hanya perangkat uji (keyfob, sensor) di scope.
- Replay/fuzzing hanya di lab terisolasi dengan perangkat milik sendiri. Jangan pernah ke perangkat
  pihak ketiga atau infrastruktur publik.
- Jangan menjadi interferensi: hindari pita penerbangan/emergensi dan jangan biarkan transmitter
  menyala saat idle.

## Langkah kerja

1. **Catat batas hukum dan scope.** Tulis pita, perangkat, lokasi, siapa yang mengizinkan, dan apakah
   transmit diperbolehkan (default: tidak). Referensi aturan lab: `references/sdr-lab-rules.md`.
2. **Siapkan rantai RX.** Antena, filter band-pass, LNA, lalu SDR (RTL-SDR untuk RX murah; HackRF/USRP
   bila butuh bandwidth atau TX berizin). Periksa gain agar tidak overload.
3. **Capture IQ.** Simpan sebagai complex float32 (`cf32`) agar tidak kehilangan presisi, atau cu8 bila
   ruang terbatas. Catat center frequency, sample rate, gain, waktu, lokasi.
4. **Lihat spektrum/waktu.** `inspectrum` untuk mencari burst dan bandwidth; pastikan frekuensi tidak
   bergeser (ppm offset) sebelum menyimpulkan modulasi.
5. **Demodulasi dan decode.** Buka capture di URH (alur: Interpretation → Analysis → Generation →
   Simulation), set modulasi (ASK/OOK, FSK, PSK), cari preamble/sync, lalu decode bit menjadi frame.
6. **Rekonstruksi frame.** Petakan field (sync, ID, counter, payload, CRC). Cek apakah ada rolling
   code atau checksum; itu menentukan apakah replay mungkin.
7. **Verifikasi di lab (opsional, berizin).** Replay hanya di ruang terisolasi untuk membuktikan klaim;
   bandingkan dengan kontrol negatif (frame tanpa syarat). Catat hasil.
8. **Tulis temuan.** Sertakan pita, modulation, struktur frame, bukti (hex/bit), dampak (mis. buka
   kunci, rekonstruksi sensor), dan rekomendasi (rotasi kode, enkripsi, autentikasi, monitor).

## Contoh

```bash
# 1) Capture 10 detik pada 433,92 MHz (2,048 MS/s, 20,48 juta sampel) sebagai cu8
rtl_sdr -f 433920000 -s 2048000 -n 20480000 -g 40 capture.iq

# 2) Decode perangkat 433 MHz yang dikenal (pasif, membaca file)
rtl_433 -r capture.iq -f 433.92M -F json | head

# 3) Lihat burst dan bandwidth
inspectrum --rate 2048000 capture.iq

# 4) Konversi cu8 ke complex float32 untuk URH/GNU Radio
python3 - <<'PY'
import numpy as np
x = np.fromfile("capture.iq", dtype=np.uint8).astype(np.float32)
x = (x - 127.5) / 127.5
iq = (x[0::2] + 1j * x[1::2]).astype(np.complex64)
iq.tofile("capture.cf32")
print(len(iq), "samples")
PY
```

```text
URH (GUI):
File → Open → capture.cf32 (format complex float32, 2.048 MS/s)
Interpretation: pilih modulasi (mis. ASK), atur threshold hingga bit terbaca
Analysis: tandai preamble/sync, lihat field berulang (ID, counter, CRC)
Simulation: ubah satu field, simulasikan tanpa transmit
```

## Edge case

- **Rolling code / hopping:** replay gagal karena counter berubah. Jangan simpulkan "aman" dari satu
  replay gagal; cek apakah frame memuat counter yang bertambah.
- **Enkripsi di atas modulasi:** bit terlihat acak; cari apakah ada keystream berulang atau nonce.
- **Frekuensi melayang:** SDR murah punya offset puluhan ppm; burst tampak miring. Kalibrasi dulu.
- **IQ swap / spektrum terbalik:** modulasi tidak decode; coba tukar I/Q atau negasi frekuensi.
- **Sample loss:** USB/CPU kurang; naikkan buffer, turunkan sample rate, atau capture lebih pendek.
- **Overload/LNA:** sinyal kuat memicu intermodulasi; turunkan gain sebelum menyalahkan protokol.
- **Sub-GHz vs 2,4 GHz:** 2,4 GHz butuh bandwidth lebih besar dan lebih padat; jangan campur capture.
- **Modulasi kompleks (GFSK, LoRa):** URH demodulator umum mungkin gagal; perlu DSP khusus.

## Kriteria selesai

- [ ] Batas hukum, pita, perangkat, dan izin TX (ya/tidak) tercatat.
- [ ] Capture tersimpan dengan center frequency, sample rate, gain, dan waktu.
- [ ] Modulasi dan struktur frame (minimal preamble + panjang + field) terdokumentasi.
- [ ] Klaim replay/forgery dibuktikan di lab atau ditandai "belum diverifikasi".
- [ ] Temuan memuat bukti hex/bit dan rekomendasi yang dapat ditindaklanjuti.

## Sumber

- GNU Radio Wiki — Reading and Writing Binary Files:
  https://wiki.gnuradio.org/index.php?title=Reading_and_Writing_Binary_Files (dibuka 2026-12-21) —
  format file IQ dan cara membaca/menulis stream biner.
- USENIX WOOT '18 — Universal Radio Hacker: A Suite for Analyzing and Attacking Stateful Wireless
  Protocols: https://www.usenix.org/system/files/conference/woot18/woot18-paper-pohl.pdf
  (dibuka 2026-12-21) — fase Interpretation, Analysis, Generation, Simulation.
- FCC — Unlicensed Operation or Operation at Variance with License:
  https://www.fcc.gov/enforcement/areas/unlicensed-operation-or-at-variance (dibuka 2026-12-21) —
  §301 melarang operasi transmitter tanpa otorisasi.
- Catatan internal: `references/sdr-lab-rules.md`.
