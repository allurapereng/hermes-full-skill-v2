---
name: dsl-vm-reverse
description: "Use when reversing a JavaScript custom DSL or VM."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse, javascript, vm, obfuscation, opcode]
triggers:
  - "reverse VM JavaScript dengan opcode kustom"
  - "bedah JSVMP / interpreter switch-case"
  - "ekstrak opcode dan constant table"
dependencies: [node, chrome, playwright, python3]
metadata:
  hermes:
    category: security
    tags: [reverse-engineering, javascript, vm, deobfuscation]
    related_skills: [js-reverse, ghidra-reverse, protocol-reverse]
---

# DSL / VM JavaScript Custom

Sebagian bundle JS bukan kode biasa, melainkan **interpreter**: satu file besar yang menjalankan
bytecode-nya sendiri (JSVMP). Tugasnya membalik lapisan itu: identifikasi VM, ekstrak tabel opcode,
pahami mesin state, lalu jalankan ulang atau angkat logikanya.

## When to use

- Bundel JS berukuran besar, satu baris, dengan IIFE dan variabel satu huruf serta `switch-case`
  raksasa yang berperan sebagai dispatcher.
- Ada kecurigaan JSVMP/interpreter (mis. token dihitung lewat loop opcode, bukan fungsi biasa).
- Perlu mengekstrak tabel opcode, constant table, atau memetakan state VM untuk analisis.
- Bukan untuk: WASM asli (magic `\0asm`) → pakai `ghidra-reverse`; JS webpack/minify biasa →
  pakai `js-reverse`; biner native → `hx-m-reverse-suite`; hanya membaca satu fungsi kecil.

## Pagar & batas

- Hanya target berizin; jangan memakai teknik ini untuk melewati kontrol penipuan atau anti-bot
  di sistem produksi milik pihak lain.
- Jangan mengeksekusi kode halaman di luar sandbox/VM; interpreter bisa menjalankan `Function` dan
  mengakses jaringan.
- Jangan menyimpan token/session nyata di laporan; bukti cukup berupa opcode dan output sintetis.
- Klaim "VM selesai di-reverse" harus disertai tabel opcode dan minimal satu fungsi yang berhasil
  direproduksi.

## Langkah kerja

1. **Klasifikasi file (5 menit).** Cek magic WASM, rasio byte nol, dan pola IIFE + variabel satu
   huruf. File `.wasm` asli dimulai `\x00asm`; JS VM murni tidak.
2. **Petakan konstanta (10 menit).** Ekstrak `var X = angka` di awal file; ini biasanya enum
   opcode/state yang dipakai alih-alih angka literal.
3. **Temukan dispatcher.** Cari fungsi dengan `switch` besar dan pola `d[7] & 31` (opcode di bit
   rendah) serta `>> 5 & 31` (sub-op). Catat nama fungsi dan variabel array state.
4. **Ekstrak opcode (15 menit).** Ambil semua `case N:` di dispatcher, kelompokkan berdasarkan isi
   (branch `d[7]=...`, call `W(C[...])`, return, alloc, exception). Hasilnya tabel opcode awal.
5. **Analisis constant table.** Cari referensi `C[9][n]` atau tabel serupa: string, nama fungsi,
   indeks. Petakan indeks ke arti; ini memberi nama pada operasi yang sebelumnya anonim.
6. **Model state machine.** Tentukan register/stack (`d[...]`), instruksi `pc`, dan aturan lompat.
   Tulis pseudocode satu iterasi loop.
7. **Runtime capture (bila statis tidak cukup).** Jalankan di browser (Playwright/Selenium + CDP),
   pasang breakpoint di dispatcher atau hook `Function`/`eval`, rekam urutan opcode dan operand saat
   fungsi target dipanggil. Lihat `references/5.md`.
8. **Reproduksi.** Bangun harness Node yang menjalankan bytecode dengan lingkungan minimal (stub
   `window`, `document`, `crypto` hanya yang teramati). Cocokkan output dengan halaman.
9. **Dokumentasikan.** Tulis tabel opcode final, peta constant table, dan batas analisis (apa yang
   belum dipahami).

## Contoh

```bash
# 1) Klasifikasi cepat
python3 - <<'PY'
import collections
data = open("target.js","rb").read()
head = data[:100]
print("magic:", head[:4])
print("zero%:", round(data.count(b"\x00")/len(data)*100, 2))
print("single-line:", data.count(b"\n") < 5, "bytes:", len(data))
PY

# 2) Konstanta dan opcode
python3 - <<'PY'
import re
s = open("target.js", errors="replace").read()
print("const:", re.findall(r"var\s+(\w+)\s*=\s*(\d+)", s[:2000])[:20])
cases = [int(x) for x in re.findall(r"case\s+(\d+):", s)]
print("case unik:", sorted(set(cases)))
PY

# 3) Referensi tabel konstanta
grep -oE 'C\[9\]\[[0-9]+\]' target.js | sort | uniq -c | sort -nr | head
```

```javascript
// Bentuk khas instruksi 32-bit: opcode | sub-op | operand
// d[7] = opcode (bit 0-4) | subop (bit 5-9) | operand (bit 10+)
const aE = d[7] & 31;        // opcode
const O  = (d[7] >> 5) & 31; // sub-operasi
const imm = d[7] >> 10;      // operand
```

## Edge case

- **Bukan VM, hanya obfuscator.io:** string array + decoder, tanpa dispatcher; pakai `js-reverse`
  dan `webcrack`, jangan paksa tabel opcode.
- **WASM tertanam sebagai Uint8Array:** cari `0,97,115,109` (magic) atau base64 `AGFzbQ`; ekstrak
  ke `.wasm` lalu pakai `wasm2wat`/Ghidra.
- **Beberapa instance VM:** satu bundle bisa memuat dua interpreter dengan tabel berbeda; pisahkan
  berdasarkan nama fungsi dispatcher.
- **Bytecode terenkripsi:** urutan opcode tampak acak; cari tabel dekode (`& 31`, XOR, mapping
  array) sebelum menyimpulkan struktur.
- **Anti-debug:** `debugger` loop atau deteksi CDP; hentikan hook, jalankan tanpa debugger, atau
  patch sementara di salinan.
- **File sangat besar:** jangan buka seluruh di editor; potong dengan `dd`/Python dan fokus ke
  fungsi dispatcher.
- **State code sukses/gagal:** nilai seperti 0/300/8778/8776/69634 adalah hasil yang dikembalikan
  ke pemanggil, bukan opcode; catat terpisah (lihat `references/4-opcode.md`).
- **Fungsi diekspor lewat registri:** nama modul (`AWSCInner.register`) bisa memberi pintu masuk;
  jangan menganggap nama fungsi ada di source.

## Kriteria selesai

- [ ] Klasifikasi file dan alasan (JS VM vs WASM vs bundle biasa) tercatat.
- [ ] Tabel opcode awal (minimal 10 opcode) dengan kategori dan bukti potongan kode.
- [ ] Peta constant table dan state machine (pc, stack/register) terdokumentasi.
- [ ] Minimal satu fungsi berhasil dijalankan ulang di harness dengan output cocok.
- [ ] Batas analisis dan asumsi yang belum terbukti ditulis jujur.

## Sumber

- WebAssembly — Binary Encoding, Modules:
  https://webassembly.github.io/spec/core/binary/modules.html (dibuka 2026-12-21) — organisasi
  section dan aturan encoding biner (pembanding untuk membedakan WASM asli).
- Check Point Research — Breaking the Seal: Static Deobfuscation of JSCeal's Compiled V8 Bytecode:
  https://research.checkpoint.com/breaking-the-seal-static-deobfuscation-of-jsceals-compiled-v8-bytecode
  (dicari) — contoh VM/bytecode yang dibungkus JS.
- tiktok-reverse-engineering (77 opcode dipetakan, disassembly bytecode):
  https://github.com/notemrovsky/tiktok-reverse-engineering (dicari).
- Referensi internal: `references/2-dsl-vm.md` (ciri), `references/3.md` (alur),
  `references/4-opcode.md` (opcode contoh), `references/5.md` (capture runtime).
