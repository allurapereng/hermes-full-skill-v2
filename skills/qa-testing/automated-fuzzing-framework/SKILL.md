---
name: automated-fuzzing-framework
description: 'Use when fuzzing binaries, parsers or APIs for crashes.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [fuzzing, aflplusplus, libfuzzer, atheris, qa-testing, security]
triggers:
  - mencari crash/memory bug di parser, library, atau binary
  - butuh harness fuzzing untuk C/C++ atau Python
  - setup CI fuzzing dengan corpus dan batas waktu
dependencies:
  - afl++ atau clang (libFuzzer) atau atheris
  - linux
  - target program yang bisa dijalankan lokal
metadata:
  hermes:
    category: qa-testing
    tags: [fuzzing, aflplusplus, libfuzzer, atheris]
---

# Automated fuzzing — cari crash sebelum attacker

Fuzzing = memberi input termutasi ke target dan mencatat crash + cakupan.
Kuncinya bukan tool, tapi **harness yang benar, corpus awal yang valid, dan
triage crash**.

## When to use

- Mencari bug di parser (PDF, gambar, arsip), library, atau binary lokal.
- Perlu bukti crash yang bisa direproduksi untuk laporan QA/keamanan.
- Menambah fuzzing ke CI untuk mencegah regresi.

**Bukan untuk:** fuzzing endpoint web (pakai ffuf/nuclei), audit kode statis
(pakai semgrep/code review), atau target yang tidak boleh dijalankan lokal.
Hanya jalankan pada sistem yang Anda miliki/berizin.

## Langkah kerja

1. **Pilih harness**: fungsi yang menerima bytes, tidak bergantung state global,
   dan deterministik. Untuk service jaringan, ubah agar membaca stdin dan jalan
   di foreground.
2. **Siapkan corpus awal** berisi 1–5 sampel valid; buat dictionary untuk format
   verbose (SQL/HTTP).
3. **Instrumentasi**:
   - AFL++: `CC=afl-cc CXX=afl-c++ ./configure --disable-shared && make` lalu
     ```bash
     mkdir -p in out
     ./afl-fuzz -i in -o out -- ./target @@
     ```
   - libFuzzer:
     ```cpp
     extern "C" int LLVMFuzzerTestOneInput(const uint8_t *Data, size_t Size) {
       DoSomethingInteresting(Data, Size); return 0;
     }
     ```
     ```bash
     clang -g -fsanitize=fuzzer,address fuzz_target.cc -o fuzz
     ./fuzz -max_total_time=300 corpus/
     ```
   - Python (atheris): instrument import target, tulis `TestOneInput`, panggil
     `atheris.Setup(sys.argv, TestOneInput)` lalu `atheris.Fuzz()`.
4. **Batasi sumber daya**: timeout per input, batas memori (`-m none` hanya bila
   ASAN butuh), dan `-max_total_time`/`-V` agar CI tidak menggantung.
5. **Triage**: reproduksi tiap crash dengan target + file crash, jalankan ulang
   dengan ASAN untuk stack trace, kelompokkan duplikat berdasarkan stack.
6. **Laporkan** crash yang reprodusibel: file input, command, stack trace,
   dan apakah reachable dari input yang tidak tepercaya.

## Edge case

- Checksum/CRC membuat fuzzer buta: matikan verifikasi di build fuzzing atau
  sediakan custom mutator.
- Target multi-thread/global state: crash bisa palsu; serialkan atau restart.
- ASAN memperbesar memori — sesuaikan limit container.
- Crash yang tidak reprodusibel di build rilis bisa jadi bug UB; tetap dicek.
- Fuzzer menemukan "crash" karena assertion aplikasi, bukan memory bug — bedakan.

## Guardrail

- Hanya fuzz target yang Anda punya izin uji; jangan arahkan ke layanan pihak lain.
- Jalankan di container/VM terisolasi; crash bisa menghabiskan disk.
- Jangan menandai crash sebagai "exploitable" tanpa analisis.
- Jangan menambah corpus berisi data pribadi.

## Kriteria selesai

- Ada harness yang bisa dijalankan ulang + perintah persisnya.
- Minimal satu crash direproduksi (atau laporan "tidak ditemukan crash dalam N
  menit" dengan cakupan yang diukur).
- Crash dikelompokkan dan disertai stack trace.

## Sumber

- https://aflplus.plus/docs/quickstartguide/
- https://llvm.org/docs/LibFuzzer.html
- https://github.com/google/atheris/
