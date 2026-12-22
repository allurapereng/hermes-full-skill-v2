# Triase Antarmuka Debug

1. Cari silkscreen: TX RX GND VCC TDI TDO TCK TMS (dan pad debug di sekitar SoC).
2. Cocokkan level tegangan (1.8/2.5/3.3/5V) sebelum menyambung.
3. Sambungkan GND dulu; mulai dari UART read-only (log boot).
4. Catat baud rate, bootloader, tombol interrupt U-Boot (jangan `saveenv`).
5. JTAG/SWD: enumerasi IDCODE; catat bila debug terkunci (eFuse/secure boot).
6. Flash: baca 2x, bandingkan `sha256sum`; simpan image asli tak tersentuh.
7. Serahkan image ke analisis firmware dengan hash dan catatan langkah.
