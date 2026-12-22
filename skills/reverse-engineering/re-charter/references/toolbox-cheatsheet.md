# Cheatsheet alat

## Biner native (ELF, PE, Mach-O)
- Header & seksi: `readelf -h -S <bin>` / `objdump -x <bin>`
- Simbol: `nm -C <bin>`
- Disassembly: `objdump -d -M intel <bin>`
- Dekompilasi: Ghidra (headless: `analyzeHeadless <proj> <nama> -import <bin>`)
- Alternatif: radare2 / rizin (`rizin -A <bin>`)
- PE: `objdump -p <bin>` untuk impor, `rabin2 -i <bin>`

## Android
- Resource & smali: `apktool d <app>.apk -o out/`
- Rebuild: `apktool b out/ -o rebuilt.apk`
- Sumber Java: `jadx -d jadx_out <app>.apk`
- Konversi jar: `d2j-dex2jar classes.dex`
- Hook runtime: Frida (`frida -U -f <paket> -l script.js`)
- Manifest: `aapt dump badging <app>.apk`

## Firmware & embedded
- Ekstraksi: `binwalk -e <firmware.bin>`
- Dump flash ESP32: `esptool.py --chip esp32 read_flash 0x0 0x400000 flash.bin`
- Partition table ESP32: `gen_esp32part.py -q partitions.bin`
- Konsol serial: `picocom -b 115200 /dev/ttyUSB0`
- Antarmuka debug: UART (TX/RX/GND), JTAG, SWD (STM32: openocd)
- Analisa logika: `sigrok-cli` dengan analyzer kompatibel

## Utilitas umum
- Hex view: `xxd <file> | less`
- Entropi: `binwalk -E <file>`
- Diff biner: `radiff2 <a> <b>` atau `cmp -l <a> <b> | head`
