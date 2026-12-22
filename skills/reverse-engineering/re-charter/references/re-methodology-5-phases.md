# Metodologi reverse engineering (5 fase)

Ikuti berurutan. Jangan lompat ke dekompilasi sebelum identifikasi dan ekstraksi selesai.

## Fase 1: Identifikasi
- `file <target>` untuk tipe & arsitektur.
- `xxd <target> | head` untuk magic bytes.
- `binwalk <target>` untuk filesystem/kompresi tersemat.
- Entropi (`binwalk -E`) untuk mendeteksi enkripsi/kompresi; entropi tinggi dan rata = terenkripsi/terkompresi.
- Catat: tipe, ukuran, arsitektur, endianness, tanda tangan terdeteksi.

## Fase 2: Ekstraksi
- Firmware: `binwalk -e`, lalu periksa hasil (SquashFS, JFFS2, SPIFFS, LittleFS, FAT).
- Android: `unzip` APK, `apktool d` untuk resource+smali, `jadx` untuk sumber Java.
- Biner native: ekstrak seksi dengan `readelf -S` / `objdump -h`.
- Catat path ekstraksi dan tabel partisi bila ada.

## Fase 3: Analisis statis
- `strings -n 6` untuk path, URL, versi, pesan debug.
- Impor/ekspor: `readelf -s`, `nm`, atau padanan di Ghidra.
- Dekompilasi entry point dan fungsi yang menangani input luar lebih dulu.
- Peta dulu pandangan bebas serangan: apa yang dilakukan, dibaca, ditulis, dan dihubungi.
- Catat: fungsi menarik, struktur data, antarmuka luar.

## Fase 4: Analisis dinamis (hanya bila lingkungan mengizinkan)
- Jalankan di lingkungan terisolasi (VM/emulator seperti QEMU).
- Trace dengan Frida (Android/desktop) atau GDB (native).
- Tangkap keluaran serial (UART) untuk target embedded.
- Catat: perilaku teramati, bedanya dengan analisis statis.

## Fase 5: Dokumentasi
- Hasilkan laporan terstruktur sesuai `scope-and-report.md`.
- Setiap klaim menempel ke bukti: string, alamat, baris log, trace.
