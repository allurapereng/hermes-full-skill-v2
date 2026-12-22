# Tahap 2 — Decompile & pulihkan simbol

Tujuan: mengubah biner/bytecode menjadi bentuk yang bisa dibaca, dan memulihkan nama yang dihapus.
Pilih **satu** alat sesuai jenis; jangan menjalankan semuanya.

## Native (ELF/PE/Mach-O)

| Kebutuhan | Alat |
|---|---|
| disassembly cepat, xref, patch | `r2` (`aaa`, `afl`, `pdf @ main`, `axt @ addr`, `wa nop`) |
| metadata tanpa masuk shell | `rabin2 -I -i -E -z` |
| decompile C-like, rename, tipe | Ghidra (`analyzeHeadless`) atau IDA |
| diff dua versi | `radiff2 -C a b`, BinDiff, Diaphora |

```bash
rabin2 -I sample          # format/arch/entry
rabin2 -i sample          # import  → E-imports
rabin2 -E sample          # export  → E-exports (DLL/SYS/so wajib)
rabin2 -zz sample         # string lebar + normal
r2 -A sample -q -c 'afl;iz~http;pdf @ main;q'
```

Ghidra headless (tanpa GUI):

```bash
analyzeHeadless proj tmp -import sample -postScript ExportDecomp.java -scriptPath .
```

Aturan decompile:

- Ganti nama fungsi saat peran jelas (`decrypt_cfg`, `check_serial`); simpan nama asli di komentar.
- Pakai tipe data yang cocok (struct konfig, enum state) — jangan biarkan `undefined4`.
- Bila decompiler menyerah (OLLVM, VMProtect, Themida): turun ke disassembly + pola, lihat `03-analisa-statis.md` bagian obfuscation.
- Satu jalur buntu → tukar alat (IDA↔r2↔Ghidra), catat yang dicoba.

## Go / Rust

Go: `go.buildid`, `runtime.main`, `main.main`, sisa `pclntab`. Urutan: `GoReSym` (atau redress / plugin IDA Go) → daftar fungsi → xref dari `main.main`. Tanpa GoReSym: cari `pclntab` via `strings -t x` pola `\xff Go buildinf:`, parse dengan skrip sendiri; interface/slice/string muncul sebagai struct 3-field (`ptr,len,cap`) — jangan salah baca.

Rust: panik string (`rust_begin_unwind`, `src/…/main.rs`), jalur crate, blok `Option`/`Result` (cmp + cabang panic). Generik menggandakan kode — mulai dari xref string, bukan dari symbol table. Async/tokio: state machine `poll`, ikuti tabel cabang.

Keduanya: jangan tenggelam di runtime; berhenti saat menemukan fungsi bisnis.

## Android / Java / Kotlin / .NET

```bash
jadx -d out --show-bad-code app.apk        # Java
jadx --single-class com.x.Login out/classes.dex
```

Kotlin: `@Metadata`, `Intrinsics.checkNotNullParameter` = artefak compiler, bukan logika.
Smali: hanya untuk hal yang tidak bisa dibaca jadx (register, patch, `const-string`).
Native `.so` di APK: perlakukan sebagai ELF, plus cari `RegisterNatives` / `JNI_OnLoad` untuk peta fungsi Java→native.

.NET: `dnSpy`/`ilspycmd` langsung membuka IL; **tidak ada IAT klasik** → pakai daftar tipe/metode dan referensi assembly sebagai `E-imports` setara. NativeAOT: perlakukan sebagai native.

## Python / WASM / JVM / lain

- `.pyc`: cocokkan versi magic, `uncompyle6`/`decompyle3` (≤3.8), `pycdc` (baru); Pyarmor → `pyarmor-static-unpack`.
- `.wasm`: `wasm2wat` lalu `wasm-decompile` → C-like; perhatikan `call_indirect` dan tabel fungsi.
- `.class`/JAR: `cfr` atau `procyon`.
- Shell/PowerShell/VBA/JS: `olevba`, `beautify`, `de4js`, `js-beautify`; JSVMP → `05` cabang js-reverse.
- UEFI/ROM: `uefi-firmware-parser`, lalu modul DXE satu per satu.

## Gerbang tahap

- [ ] Alat dan perintah tercatat; keluaran nyata tersimpan (bukan "sudah didecompile").
- [ ] `E-imports` (atau padanan .NET) dan `E-exports` untuk DLL/SYS/so terisi.
- [ ] Fungsi kunci sudah dinamai dan beralamat, atau alasan gagal decompile tercatat.
- [ ] Bila sampel terpack dan IAT sampah: `quality=packed` pada Evidence.

Tanpa gerbang ini, tahap 3 akan menghabiskan waktu pada fungsi runtime.
