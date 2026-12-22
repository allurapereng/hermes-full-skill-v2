# Tahap 3 — Analisa statis

Tujuan: temukan peran fungsi, data rahasia, dan titik lemah **tanpa menjalankan** sampel. Ini tahap
paling mudah menghasilkan kesimpulan salah; setiap klaim harus menunjuk alamat/fungsi.

## Mulai dari import, bukan dari awal berkas

`E-imports` sudah ada dari tahap 2. Kelompokkan, lalu cari **klaster** (bukan API tunggal):

| Klaster | Contoh |
|---|---|
| injeksi | `WriteProcessMemory` + `CreateRemoteThread` + `VirtualAllocEx` |
| ransomware | `CryptEncrypt`/`CryptAcquireContext` + `FindFirstFile`/`DeleteFile` |
| unduh + persistensi | `URLDownloadToFile`/`WinHttp*` + `RegSetValue`/`CreateService` |
| kredensial | `CryptUnprotectData`, `LsaEnumerateLogonSessions`, `SamIConnect` |
| rekam | `SetWindowsHookEx`, `GetAsyncKeyState`, `waveIn*` |

`CreateFile`/`ReadFile` sendirian = noise. Import yang "terlalu bersih" (hanya kernel32/ntdll) →
curigai `LoadLibrary`+`GetProcAddress`; pindah ke dinamis untuk menangkap API di memori.

## String dan xref

```bash
strings -n 5 sample | grep -Ei 'http|api|token|key|pass|salt|\.onion|/etc/|C:\\'
rabin2 -z sample | grep -iE 'flag|secret|config'
r2 -A sample -q -c 'izz~http;axt @@ str.*;q'
```

String berguna: URL/domain, path konfigurasi, nama mutex, pesan galat spesifik, User-Agent, nama kelas
Java. String panjang acak = base64/terkompresi → coba decode. String yang hanya muncul di satu fungsi
sempit biasanya penanda fungsi itu.

## Kriptografi

Pola yang harus dikenali lebih dulu, sebelum menebak algoritme:

- tabel 256 byte konstan → S-box AES atau tabel substitusi kustom;
- konstanta `0x67452301/0xEFCDAB89` → MD5/SHA keluarga;
- putaran `rol/ror` + XOR + tambah → ARX (RC5/RC6/XXTEA/ChaCha);
- XOR kunci satu byte → brute 256; XOR dengan prefiks diketahui (`flag{`, `CTF{`, `PK\x03\x04`).

Arah perbandingan menentukan cara membalik: bila `transform(input) == target`, balik transformasinya;
bila `transform(target) == input`, flag adalah hasil transformasi target (jalankan transform ke target).

Kunci tertanam = jalur tercepat: cari `const`/`mov` 16/32 byte ke fungsi kripto, atau seeding RNG
(`srand(time)`) yang bisa diprediksi.

## Obfuscation & anti-disassembly

| Gejala | Tindakan |
|---|---|
| control-flow flattening (dispatcher `switch` besar) | tandai state var, petakan blok per nilai, atau pakai `deflat` |
| MBA (`x+y-(x&y)-(x|y)`) | sederhanakan dengan `simplify`/`msynth` |
| junk byte / instruksi tumpang tindih | disassemble linear vs rekursif, patch `jmp` |
| opaque predicate | evaluasi dengan angr/z3, buang cabang mati |
| nanomites (SIGTRAP + tabel) | catat handler, lihat tabel indeks di dinamis |
| VM kustom (`vm_opcode`/handler table) | petakan handler→semantik, tulis ulang sebagai kode |

OLLVM: `deflat.py`, `snow`; deobfuscation framework: `Miasm`, `Triton`, `angr`. Jangan menulis ulang
algoritme sebelum semantik satu blok terbukti dari beberapa sampel nilai.

## Anti-analisis statis

Cek cepat sebelum percaya hasil: `ptrace(PTRACE_TRACEME)`, baca `/proc/self/status` (`TracerPid`),
`rdtsc`/`clock_gettime` selisih waktu, `CPUID` hypervisor bit, MAC/disk VM, `NtQueryInformationProcess`,
`PEB.BeingDebugged`, TLS callback, scan `INT3`, hash diri sendiri. Bypass: patch, `LD_PRELOAD`, atau
lewati lewat dinamis. Catat setiap patch sebagai `E-patch` + offset.

## Firmware: analisa rootfs

```bash
grep -RInE 'system\(|popen\(|sprintf\(|strcpy\(' squashfs-root/usr/sbin squashfs-root/www 2>/dev/null
find squashfs-root -name '*.conf' -o -name 'passwd' -o -name 'shadow' -o -name '*.pem'
cat squashfs-root/etc/shadow; cat squashfs-root/etc/inittab
```

Prioritas: CGI yang memanggil shell tanpa kutip, `httpd`/`lighttpd` versi usang, kunci privat/hash
admin, `telnetd` tanpa autentikasi, NVRAM default, skrip `rcS` yang menjalankan berkas dari `/tmp`.
Versi pustaka → CVE publik; catat versi persis, jangan sebut "rentan" tanpa nomor.

## APK / mobile

Manifest: `android:exported="true"` tanpa izin, `debuggable`, `allowBackup`, `usesCleartextTraffic`,
receiver tanpa validasi. Kode: kunci API di `BuildConfig`/`strings.xml`, pinning di
`TrustManager`/`CertificatePinner`, root detection di `Runtime.exec("su")`, enkripsi lokal dengan kunci
statis. Native `.so`: `RegisterNatives` menyembunyikan nama → petakan lewat tabel JNI.

React Native/Flutter: cari `index.android.bundle`/`libapp.so`, bukan kelas Java.

## EDR & telemetri (Windows)

Empat permukaan yang dimonitor dan padanannya:

| Permukaan | Titik yang dibaca | Lawan |
|---|---|---|
| user-mode `ntdll` hook | prolog `jmp` pada `Nt*` | fresh ntdll, indirect syscall, HWBP |
| kernel callback | `!object \Callback`, `Ps/Cm/Ob` | stack spoof, rantai pemicu legal |
| ETW | `EtwEventWrite`, provider TI | patch `EtwEventWrite`, `NtTraceControl` |
| AMSI | `AmsiScanBuffer` di `amsi.dll` | patch `mov eax,0x80070057; ret`, HWBP, salinan `amsi.dll` |

Deteksi hook: bandingkan `.text` `ntdll` di disk vs memori (`mov r10,rcx; mov eax,SSN; syscall` adalah
prolog bersih). Alat: `pe-sieve /pid <pid> /shellc 3 /modules 3`, `fltmc filters`,
`Get-Service | ? Name -match 'CSAgent|SentinelAgent|elasticendpoint|MsMpEng|sysmon'`.

Urutan bypass penting: ETW → AMSI → unhook. Unhook lebih dulu memicu alarm.

## Web & API pada aset

Bagian ini dipakai saat target punya permukaan HTTP, bukan biner. Tetap di bawah disiplin tahap 3:
bukti dulu, perluas kemudian.

Gerbang: `auth.status=granted`, `in_scope.assets` tidak kosong, `network_profile` sah, daftar larangan
sudah dibaca.

```bash
# header browser dulu bila curl polos dapat 403 access-policy / CF-RAY
curl -sS -D - -o /dev/null --max-time 15 \
  -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36" \
  -H "Accept: application/json" -H "Origin: https://app.example" -H "Referer: https://app.example/" \
  "https://api.example/v1/health"

curl --globoff -sS "https://target/?__proto__%5Bx%5D=1"   # [] jangan jadi range
```

Urutan kerja: **surface** (rute, parameter, peran) → **sink** (SQLi, XSS, SSRF, IDOR/BOLA, unggah) →
**chain** (gabung dua temuan jadi dampak). Tanpa surface yang dipetakan, sink hanya tebakan.

- SPA yang membalas 200 dengan ukuran sama di semua path = rute front-end, bukan API.
- `innerHTML = <hasil fetch>` adalah pola XSS gudang; uji dengan payload yang tak di-encode.
- Prototipe pollution: kirim `__proto__[x]`, cek efek di respons berikutnya, bukan hanya status.
- Kalibrasi ffuf/nuclei lebih dulu (soft-404, ukuran baseline) supaya hasil bukan pantulan.
- Uji otorisasi dengan dua akun berbeda level; ID milik akun lain adalah bukti terkuat.
- Tiap hit langsung jadi `E-*` (permintaan + respons utuh); "menarik" bukan status bukti.

## Lain-lain

- **.NET**: baca IL, bukan assembly; obfuscator (ConfuserEx) → dump metode saat runtime.
- **Kernel driver**: `DriverEntry`, `IRP_MJ_*`, `DeviceIoControl` handler; cari IOCTL tanpa
  `ProbeForRead/Write`.
- **Binary diff**: samakan basis, `radiff2 -C`, fokus pada fungsi yang berubah di sekitar patch.
- **Bootloader/MBR**: 512-byte pertama, `int 10h/13h`, rantai `jmp`; jalankan di QEMU+GDB.
- **Hardware/MMIO**: alamat register, urutan tulis, encoding periferal (HD44780, AES MMIO).

## Gerbang tahap

- [ ] Fungsi kunci + alamat + peran tertulis di Evidence.
- [ ] Jalur data rahasia→pemakaian jelas (bukan "ada string kunci").
- [ ] Setiap klaim punya alamat atau baris keluaran alat.
- [ ] Bila 15 menit tanpa jalur kunci: pindah dinamis (jangan menambah jam statis).
