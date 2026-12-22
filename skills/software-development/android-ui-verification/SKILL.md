---
name: android-ui-verification
description: "Use when verifying Android UI over adb."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [android, adb, ui-testing, react-native, emulator]
triggers:
  - "verify Android UI change with adb"
  - "dump uiautomator hierarchy and screenshot"
  - "automate tap swipe text on emulator"
dependencies: [adb, bash]
metadata:
  hermes:
    category: software-development
---

# Android UI verification

## When to use

- Memverifikasi perubahan UI di aplikasi React Native atau Android native.
- Debug otonom untuk masalah layout atau bug interaksi.
- Mengambil screenshot otomatis dan bukti hierarki UI untuk PR.

**Bukan untuk:** pengujian unit logika murni, uji iOS, atau instrumentasi Espresso/Detox yang lengkap.

## Langkah kerja

1. Prasyarat: emulator/perangkat berjalan, `adb` di PATH, aplikasi debug build untuk logcat.
   Cek perangkat: `adb devices`; set `ANDROID_SERIAL=<serial>` bila lebih dari satu.
2. Kalibrasi: `adb shell wm size` (dan `wm density` bila perlu).
3. Inspeksi state: `adb shell uiautomator dump /sdcard/view.xml && adb pull /sdcard/view.xml ./artifacts/view.xml`.
   Baca `bounds` dan `content-desc`/`resource-id`; jangan menebak koordinat.
4. Interaksi:
   - Tap: `adb shell input tap <x> <y>` — pakai titik tengah `[x1,y1][x2,y2]` = `((x1+x2)/2, (y1+y2)/2)`.
   - Swipe: `adb shell input swipe <x1> <y1> <x2> <y2> <duration_ms>`.
   - Teks: `adb shell input text "pesan"` (spasi memakai `%s`; karakter khusus terbatas).
   - Tombol: `adb shell input keyevent <code>` (66 = Enter, 4 = Back).
5. Verifikasi: polling state dengan timeout berbatas untuk teks yang diharapkan; screenshot `adb shell screencap -p /sdcard/screen.png && adb pull /sdcard/screen.png ./artifacts/<nama>.png`; log `adb logcat -d | awk '/ReactNativeJS/' | tail -n 20`.
6. Bersihkan artefak bila perlu; laporkan bukti (path screenshot/XML) dan langkah yang berhasil/gagal.

Atau pakai skrip: `ANDROID_SERIAL=<serial> bash scripts/verify_ui.sh <nama_artifact>`.

## Contoh

```bash
export ANDROID_SERIAL=emulator-5554
adb shell wm size
adb shell uiautomator dump /sdcard/view.xml && adb pull /sdcard/view.xml ./artifacts/view.xml
adb shell input tap 540 1920
adb shell input text "hello%sworld"
adb shell input keyevent 66
adb shell screencap -p /sdcard/screen.png && adb pull /sdcard/screen.png ./artifacts/test_result.png
```

```bash
# Android CLI (opsional, bila tersedia): dump terstruktur + diff antar-langkah
android layout --diff
android screen capture --annotate -o ./artifacts/screen.png
```

## Edge case

- `uiautomator dump` bisa gagal pada WebView atau animasi; gunakan screenshot (dan `screen capture --annotate` bila ada) lalu periksa visual.
- Jika dump gagal/tidak menemukan teks yang diharapkan, berhenti dan diagnosis — jangan blind-tap.
- Delay tetap bukan verifikasi; polling state dengan timeout berbatas.
- `input text` tidak mendukung semua karakter khusus; gunakan `%s` untuk spasi.
- Logcat tanpa `ReactNativeJS` bukan kegagalan adb; `pipefail` menjaga kegagalan koleksi.
- Beberapa perangkat: selalu `-s <serial>`.

## Guardrail

- Hanya mengetuk titik tengah elemen dari dump yang terbaca, bukan tebakan.
- Jangan menganggap keluaran alat sebagai pengganti validasi lingkungan spesifik, pengujian, atau review ahli.
- Jangan meninggalkan artefak di `/sdcard` atau mengubah data aplikasi tanpa alasan.

## Kriteria selesai

- Screenshot dan XML tersimpan di `./artifacts`; state yang diharapkan terbukti lewat polling.
- Exit code skrip 0 (bila memakai `verify_ui.sh`) dan log relevan tertangkap.
- Bukti dilampirkan di laporan/PR.

## Sumber

- https://developer.android.com/tools/adb — komponen adb dan pemakaian dasar.
- https://github.com/skydoves/android-testing-skills/blob/main/adb/control/injecting-input-and-state/SKILL.md — `input tap/swipe/text`, `wm size`, keyevent, jebakan `svc`.
- https://developer.android.com/agents/skills/devtools/android-cli/references/interact — `android layout --diff`, `screen capture --annotate`.
- Skrip lokal: `scripts/verify_ui.sh` (butuh `ANDROID_SERIAL`).
