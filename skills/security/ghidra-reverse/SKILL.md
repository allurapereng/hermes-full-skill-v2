---
name: ghidra-reverse
description: "Use when decompiling binaries offline with Ghidra."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse, ghidra, decompiler, headless]
triggers:
  - "decompile biner dengan Ghidra"
  - "analisis headless banyak sampel"
  - "tulis skrip Ghidra / PyGhidra"
dependencies: [ghidra, java, python3, pyghidra]
metadata:
  hermes:
    category: security
    tags: [reverse-engineering, ghidra, decompiler]
    related_skills: [ida-reverse, binary-ninja-reverse, dsl-vm-reverse, protocol-reverse]
---

# Ghidra Reverse Engineering

Jalur reverse gratis/open-source: impor biner, biarkan auto-analysis membangun daftar fungsi dan
xref, lalu baca dekompilasi fungsi yang relevan. Ghidra kuat untuk **batch headless** dan otomasi
script, sehingga cocok untuk tugas berulang dan CI.

## When to use

- Tidak ada lisensi IDA, atau butuh solusi open-source yang dapat diskrip.
- Perlu menganalisis banyak sampel sekaligus (batch `analyzeHeadless`) atau pipeline otomatis.
- Ingin menulis script Java/PyGhidra untuk ekspor fungsi, xref, atau pattern.
- Bukan untuk: deep-dive interaktif dengan plugin IDA yang sudah ada (pakai `ida-reverse`);
  biner .NET (pakai `dotnet-reverse`); APK (pakai `mobile-reverse`); membaca pseudocode tanpa
  menjalankan verifikasi dinamis sama sekali.

## Pagar & batas

- Hanya sampel yang diizinkan; malware dijalankan/dibuka di VM terisolasi atau tidak dijalankan sama sekali.
- Jangan menulis hasil dekompilasi sebagai "kode sumber asli"; itu pseudocode dengan asumsi analisis.
- Klaim perilaku harus diverifikasi dinamis (GDB/Frida) atau lewat data; jangan hanya dari nama fungsi.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Langkah kerja

1. **Siapkan.** Pastikan JDK dan `GHIDRA_HOME` benar. `analyzeHeadless` ada di
   `$GHIDRA_HOME/support/analyzeHeadless`.
2. **Impor dan analisis.** GUI: New Project → Import → Analyze. Untuk batch, satu perintah headless
   dengan `-import`. Catat bahasa/compiler yang terdeteksi dan image base.
3. **Orientasi.** Cari string menarik (Search → For Strings), lihat entry point, ekspor, dan
   impor API (mis. `recv`, `CryptEncrypt`). Ikuti xref untuk menemukan fungsi pemanggil.
4. **Fokus ke fungsi kunci.** Dekompilasi dari string/xref balik. Rename fungsi dan variabel,
   tambahkan Plate Comment untuk hipotesis. Simpan perubahan.
5. **Verifikasi dinamis.** Jalankan sampel di VM/GDB; pasang breakpoint pada alamat yang sama.
   Bandingkan argumen dan hasil dengan pseudocode.
6. **Batch headless.** Pakai `-postScript` untuk mengekspor semua dekompilasi ke file, lalu grep.
7. **PyGhidra (opsional).** Untuk analisis dengan Python dan library eksternal; butuh Ghidra 12.0+.
8. **Catat.** Simpan daftar fungsi penting (alamat, nama, alasan) dan langkah reproduksi.

## Contoh

```bash
export GHIDRA_HOME=/opt/ghidra
# Import + analisis + jalankan script pasca-analisis
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghproj SampleProj \
  -import ./sample.bin \
  -scriptPath ./scripts \
  -postScript ExportDecomp.java ./out/decomp.txt

# Proses ulang project yang sudah ada tanpa analisis
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghproj SampleProj \
  -process sample.bin -noanalysis -postScript Xrefs.java
```

```java
// scripts/ExportDecomp.java — ekspor semua fungsi yang sudah didekompilasi
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;

public class ExportDecomp extends GhidraScript {
    @Override
    public void run() throws Exception {
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        while (it.hasNext()) {
            Function f = it.next();
            DecompileResults r = di.decompileFunction(f, 60, monitor);
            if (r != null && r.decompileCompleted()) {
                println("==== " + f.getEntryPoint() + " " + f.getName());
                println(r.getDecompiledFunction().getC());
            }
        }
        di.dispose();
    }
}
```

```python
# PyGhidra — API terbaru (Ghidra 12.0+); open_program sudah deprecated
import pyghidra
pyghidra.start()
with pyghidra.open_program("/tmp/sample.bin", analyze=True) as flat_api:
    program = flat_api.getCurrentProgram()
    print(program.getName(), program.getLanguage().getLanguageID())
```

## Edge case

- **Dekomposisi gagal sebagian:** fungsi dengan stack rusak/indirect jump sering salah; cek
  assembly dan references manual, jangan percaya pseudocode buta.
- **x86 vs ARM/Thumb:** mode Thumb bisa salah dideteksi; set language/compiler manual saat impor.
- **Fungsi tidak dikenali:** stripped binary; mulai dari entry point dan panggilan impor.
- **Analisis timeout:** naikkan timeout atau analisis per segmen; `-analysisTimeoutPerFile` di headless.
- **Script path:** `-postScript` hanya menemukan script di `$GHIDRA_HOME/Ghidra/Features/*/ghidra_scripts`
  atau `-scriptPath`; path relatif sering gagal.
- **Perubahan tidak tersimpan:** headless perlu `-readOnly` atau simpan eksplisit; jangan kira
  hasil rename tersimpan otomatis.
- **Malware anti-analysis:** cek VM detection; jangan jalankan di host analisis.
- **Versi:** versi Ghidra 11 vs 12 punya API berbeda. Di Ghidra 12+, script `.py` hanya jalan
  lewat PyGhidra (Jython menjadi ekstensi opsional); script `.java` tetap jalan di `analyzeHeadless`.

## Kriteria selesai

- [ ] Hash sampel dan versi Ghidra dicatat.
- [ ] Fungsi kunci punya alamat, nama, dan alasan dipilih.
- [ ] Klaim algoritma diverifikasi dinamis atau ditandai "static-only".
- [ ] Script/command dapat dijalankan ulang dan menghasilkan output yang sama.
- [ ] Project dan lampiran tersimpan; tidak ada perubahan pada sampel asli.

## Sumber

- Ghidra — Headless Analyzer README:
  https://raw.githubusercontent.com/NationalSecurityAgency/ghidra/master/Ghidra/RuntimeScripts/support/analyzeHeadlessREADME.md
  (dibuka 2026-12-21) — `-import`, `-process`, `-preScript`, `-postScript`, `-scriptPath`.
- Ghidra — PyGhidra README:
  https://raw.githubusercontent.com/NationalSecurityAgency/ghidra/stable/Ghidra/Features/PyGhidra/src/main/py/README.md
  (dibuka 2026-12-21) — `pip install pyghidra`, Ghidra 12.0+, API `program_context`/`open_program`.
- Contoh script ekspor dekompilasi headless (Java; catatan: Ghidra 12+ hanya menjalankan `.py`
  lewat PyGhidra):
  https://github.com/EncidXVII/claude-reverse-engineering-skill/blob/main/skills/reverse-engineering/scripts/ghidra/DecompileExport.java
  (dibuka 2026-12-21).
- Cheat sheet internal: `references/ghidra-cheatsheet.md`.
