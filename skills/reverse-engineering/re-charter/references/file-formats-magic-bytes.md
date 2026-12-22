# Format berkas & magic bytes

| Format | Magic (hex) | Catatan |
|---|---|---|
| ELF | 7F 45 4C 46 | Byte 4: 1=32-bit, 2=64-bit. Byte 5: 1=little, 2=big endian. |
| PE (Windows) | 4D 5A (MZ), lalu PE\0\0 di offset e_lfanew | Baca DOS header untuk menemukan PE header. |
| Mach-O | FE ED FA CE / FE ED FA CF / CA FE BA BE (fat) | Fat berisi beberapa arsitektur. |
| DEX (Android) | 64 65 78 0A (dex\n) | Diikuti digit versi, mis. 035. |
| APK | 50 4B 03 04 (ZIP) | APK = ZIP berisi AndroidManifest.xml + classes.dex. |
| SquashFS | 68 73 71 73 (hsqs, little endian) | Umum di OpenWrt/embedded Linux. |
| gzip | 1F 8B | Cari gzip tersemat di firmware. |
| ESP32 app image | E9 | Byte header; seksi menyusul. |
| ESP32 partition table | AA 50 di offset 0x8000 | Entri 32 byte. |

## Tabel partisi ESP32 (partitions.csv)
Name, Type, SubType, Offset, Size

nvs, data, nvs, 0x9000, 0x5000
otadata, data, ota, 0xe000, 0x2000
app0, app, ota_0, 0x10000, 0x1E0000
spiffs, data, spiffs, 0x1F0000, 0x10000

Pastikan offset selaras (biasanya 0x1000) dan ukuran tidak tumpang tindih.

## Cek cepat
- Pastikan format dengan `file` sebelum percaya ekstensi.
- Entropi tinggi tanpa magic dikenal = kemungkinan terenkripsi/terkompresi, jangan dituduh rusak.

## Target berulang
Lengkapi dengan spesifikasi board-mu sendiri.

### ESP32 (klasik)
- Flash biasanya 4 MB, cek datasheet modul.
- Partition table default di 0x8000; tabel kustom di partitions.csv.
- Bootloader di 0x1000, app di 0x10000.
- Secure boot & flash encryption: cek efuse sebelum membaca apa pun.
- Build: ESP-IDF (idf.py) atau PlatformIO.

### ESP32-S3 / ESP32-C3
- Beda di USB-JTAG dan konfigurasi flash. Verifikasi chip dengan `esptool.py chip_id`.

### STM32 (Cortex-M)
- Vector table di awal flash (default 0x08000000).
- Debug: SWD via ST-Link, `openocd -f interface/stlink.cfg -f target/stm32f1x.cfg`.
- Readout protection (RDP): bila aktif, dump memori terblokir.
