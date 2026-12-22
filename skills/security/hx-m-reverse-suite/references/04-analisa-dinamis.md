# Tahap 4 — Analisa dinamis

Tujuan: melihat nilai nyata saat berjalan (kunci, flag, API yang dipanggil) ketika statis buntu.
Aturan: hanya pada sampel terisolasi atau perangkat yang diizinkan; snapshot dulu.

## Dasar Linux

```bash
strace -f -s 400 -o run.strace ./sample        # syscall: berkas, socket, exec
ltrace -f -s 400 -o run.ltrace ./sample        # pustaka: strcmp, memcpy, kripto
./sample AAAA                                  # input uji panjang seragam
```

`strace`/`ltrace` menangkap nilai pada batas API — sering langsung memperlihatkan flag atau kunci.
Pembanding `strcmp`/`memcmp`: lihat argumen saat panggilan.

GDB untuk biner PIE:

```bash
gdb -q ./sample
start                      # resolusi base PIE lebih dulu
b *main+0xca               # breakpoint relatif
run
x/s $rsi                   # dump hasil perhitungan
catch syscall ptrace       # bila anti-debug
```

Strategi dump memori: biarkan program menghitung jawaban, hentikan di **perbandingan terakhir**, lalu
baca buffer. Perbandingan palsu/decoy sering berderet dengan pesan sukses berbeda — pasang breakpoint di
yang terakhir, bukan yang pertama.

## Frida (Android & native)

```bash
frida-ps -U                                  # daftar proses
frida -U -f com.target.app -l hook.js --no-pause
frida -U -p <pid> -l hook.js
```

Pola hook yang terbukti berguna: `Java.perform` + `Java.use` pada kelas login/sign/kripto, `Interceptor.attach`
pada `SSL_read`/`SSL_write`, `nativePointer` untuk `libssl` pinning, `SharedPreferences`/SQLite untuk data
lokal, `DexClassLoader` untuk dump DEX.

Bypass standar: SSL pinning (TrustManager + OkHttp `CertificatePinner`), root detection, emulator,
anti-debug. Toolkit siap pakai: `frida-bypass-kit`, `objection` (`android sslpinning disable`,
`android root disable`).

Jebakan: hook terlalu dulu sebelum `Application.onCreate`; proses restart setelah crash; nama kelas
di-obfuscate (cari lewat `enumerateLoadedClasses`, filter paket aplikasi).

## Emulasi & firmware

User-mode (paling murah): salin `qemu-<arch>-static` ke rootfs, `chroot` lalu jalankan target; atau
`qemu-mipsel-static -L squashfs-root/ squashfs-root/usr/sbin/httpd`. Bedakan endian: `mipsel` vs `mipseb`
dari `file`.

Full-system: Firmadyne (`./scripts/makeImage.sh <iid>` → `./scripts/run.sh <iid>`) atau FAT (`sudo ./fat.py fw.bin`).
Bila layanan mati: lengkapi node `/dev/`, samakan nama antarmuka, tambahkan NVRAM default.

Uji dari host: `curl -i http://<ip-emulasi>/`, lalu `ffuf`/`nuclei`, terakhir AFL++ (`-Q` mode qemu) atau
boofuzz pada parser. Simpan input pemicu crash.

## Desktop & web (GUI)

`agent-browser` untuk halaman: `open` → `snapshot -i` (dapat `@e1`) → `click`/`fill` → `get text` →
`close` (wajib, bila tidak proses bocor). Untuk aplikasi Windows (IDA/x64dbg/Wireshark) pakai OpenReverse
mode CUA/UIA; jaringan desktop diamati lewat mitmproxy bawaan.

Tangkapan jaringan: `mitmproxy`/`mitmdump -s save.py` pada perangkat dengan proxy di-set; sertifikat CA
dipasang di perangkat lab. Semua permintaan dicatat ke Evidence.

## Instrumentasi lanjutan

| Alat | Kapan |
|---|---|
| angr | constraint atas flag, cabang besar |
| Unicorn | emulasi potongan kode/dekripsi tanpa OS |
| Qiling | emulasi lintas platform dengan syscall |
| Triton | symbolic + taint pada satu fungsi |
| pin | hitung instruksi (side channel) |

Emulasi potongan kode: siapkan peta memori, isi register/stack, jalankan sampai `ret`, baca hasil.
Kesalahan pemetaan memori adalah penyebab tersering hasil sampah.

## Windows / EDR

Urutan: identifikasi EDR → patch ETW (`EtwEventWrite` → `ret`) → patch AMSI → unhook `ntdll`. Verifikasi
tiap langkah dengan `pe-sieve` dan log Sysmon (Event 1/7/8/10). `x64dbg` untuk breakpoint; `windbg` hanya
bila ada debugging kernel.

Reflektif memuat salinan `amsi.dll` atau HWBP adalah opsi saat patch byte terdeteksi. Catat mana yang
dipakai dan mengapa.

## Kontrol negatif

Sebelum menyimpulkan, jalankan skenario yang seharusnya **tidak** memberi hasil:

- input salah panjang → jalur galat, bukan sukses;
- berkas non-target dengan alat yang sama → tidak ada temuan sama;
- ulangi perintah penentu 2× → keluaran sama (bukan kebetulan).

## Gerbang tahap

- [ ] Ada satu keluaran runtime nyata (buffer, kunci, respons) yang menjawab pertanyaan.
- [ ] Perintah + keluaran tersimpan, bisa diulang pada snapshot yang sama.
- [ ] Bila hook/emulasi gagal: galat dan penyebabnya tercatat, bukan "tidak bisa".
- [ ] Sampel dijalankan di isolasi; snapshot diambil sebelum eksekusi.
