---
name: hx-m-reverse-suite
description: "Use when reversing APK, firmware or binaries into PoC."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse-engineering, apk, firmware, ghidra, frida]
triggers:
  - "bongkar ELF/PE/Mach-O, APK/so, firmware, atau biner tanpa simbol"
  - "perlu jalur unpack sampai bukti PoC yang bisa diulang"
  - "reverse biner Go/Rust yang distrip atau analisa dinamis dengan Frida"
dependencies: [ghidra, jadx, apktool, frida, radare2, binwalk, gdb, objdump, python3]
metadata:
  hermes:
    category: security
    tags: [reverse, apk, firmware, ghidra, frida]
    related_skills: [ghidra-reverse, js-reverse, malware-analysis, digital-forensics]
---

# Suite reverse: satu tahap pada satu waktu

Empat tahap berurutan — **unpack → decompile → analisa → buktikan**. Tiap tahap punya berkas sendiri; baca hanya tahap yang sedang dijalankan. Urutan ini yang menjaga hasil bisa diulang: melewati tahap membuat kesimpulan bertumpu pada tabel import sampah atau tebakan.

Kata kunci cakupan: reverse engineering, RE, bongkar, unpack, decompile, disassemble, triage malware, pemulihan simbol, bypass anti-debug, hook, emulasi, bukti PoC.

## When to use

- APK/Android, firmware IoT, biner Go/Rust, atau biner tanpa simbol perlu dibongkar.
- Ada berkas yang harus dibongkar: ELF/PE/Mach-O, APK/`.so`, firmware `.bin`/OTA, `.pyc`, WASM, JAR, skrip ter-obfuscate.
- Perlu jalur tetap dari "berkas asing" sampai bukti yang bisa diulang orang lain, termasuk untuk biner Go/Rust yang distrip.
- Mengukur/menembus EDR di host lab, atau mereview paket kasus sebelum diserahkan.
- Perlu diagram alur atau laporan dari hasil reverse yang sudah terbukti.

Bukan untuk: audit kode sumber murni (pakai `code-audit`), CTF multi-jalur (`hx-m-ctf-jalur`), web/API tanpa biner (`hajar-web`), atau satu perintah alat tunggal (pakai skill satuan `radare2`/`apk-reverse`).

## Pilih tahap

| Tahap | Pertanyaan yang dijawab | Berkas |
|---|---|---|
| 1 Unpack | Berkas apa ini, dan bagaimana bungkusnya dibuka? | `references/01-unpack.md` |
| 2 Decompile | Bentuk terbaca & nama fungsi dipulihkan | `references/02-decompile.md` |
| 3 Analisa statis | Fungsi mana yang penting, data apa yang dibawa | `references/03-analisa-statis.md` |
| 4 Analisa dinamis | Nilai nyata saat berjalan bila statis buntu | `references/04-analisa-dinamis.md` |
| 5 Buktikan | Bukti, review, diagram, serah terima | `references/05-buktikan.md` |

Tahap 3 dan 4 boleh bergantian (statis↔dinamis), tetapi tidak boleh melompati tahap 1–2 tanpa catatan kegagalan. Tahap 5 selalu terakhir.

## Prasyarat

- Sampel di direktori kasus; snapshot/isolasi sebelum eksekusi apa pun.
- `scope.md` berisi izin, target, dan batas; untuk pentest `auth.status=granted` wajib.
- Alat dicek nyata, bukan diasumsikan: `command -v file strings rabin2 r2 jadx apktool binwalk gdb frida`.
- Bila alat tidak ada, sebutkan penggantinya (mis. `file`+`objdump`+`readelf` saat `r2` absen) — jangan berpura-pura.

## Prosedur

1. Catat hash SHA-256 dan `file`; tentukan jenis dari magic bytes.
2. Jalankan tahap 1 sampai bungkus terbuka atau kegagalan tercatat dengan alat yang dicoba.
3. Tahap 2: decompile satu alat yang cocok; isi `E-imports` (atau padanan .NET) dan `E-exports` untuk DLL/SYS/so.
4. Tahap 3: mulai dari klaster import, lanjut string/xref, tandai fungsi kunci dengan alamat.
5. Bila 15 menit tanpa jalur kunci, pindah tahap 4; jangan menambah jam statis.
6. Tahap 5: satu record `E-*` per temuan, hash artefak, kontrol negatif, review `--strict`, baru serah.
7. Tulis `decision_delta` di `timeline.md` tiap pindah tahap; state lain cukup dirujuk.

## Perintah kunci

```bash
# 0) Triage + bukti fixed-point
sha256sum sample.bin; file sample.bin
command -v ghidraRun analyzeHeadless jadx apktool frida r2 binwalk

# 1) Unpack
binwalk -e firmware.bin                 # firmware
./apktool d -f app.apk -o unpacked/     # APK -> smali + resources

# 2) Decompile
jadx -d out/ app.apk                    # Java pseudo-source
ghidraRun                               # GUI; atau headless di bawah

# Ghidra headless (penting untuk batch/remote)
$GHIDRA_HOME/support/analyzeHeadless /tmp/ghidra-proj MyProj \
  -import sample.bin -postScript scripts/export_decomp.py

# 4) Dinamis
frida -U -f com.example.app -l hook.js --no-pause
frida-trace -U -f com.example.app -i "open*"

# 5) Review bukti
python3 scripts/review_case.py <case> --verify-hashes --strict
```

Versi yang dipakai saat ditulis (2026-12): **Ghidra 12.2** (rilis 22 Okt 2026; 12.0 Dec 2025 menambah emulator simbolik Z3, abstract interpretation decompiler berbasis LiSA, dan Data Graph), **Frida 17.32.1**, **jadx 1.5.7**. Di VPS ini `forge`/`cast`/`slither`/`halmos` tersedia; Ghidra, jadx, apktool, Frida, r2, binwalk belum terpasang — pasang dulu atau sebut alat pengganti, jangan mengklaim sudah didekompilasi.

## Kriteria selesai

- Pertanyaan awal terjawab oleh keluaran alat, bukan ringkasan.
- Tiap klaim menunjuk `E-*` berisi perintah yang bisa diulang pada snapshot yang sama.
- `python3 scripts/review_case.py <case> --verify-hashes --strict` lulus tanpa galat.
- Batas cakupan (bagian belum terbaca, hook gagal, alat absen) ditulis di laporan.

## Jebakan

- Analisa statis pada sampel terpack menghasilkan import sampah; selesaikan unpack dulu atau tandai `quality=packed`.
- Import "terlalu bersih" = curigai `LoadLibrary`+`GetProcAddress`, bukan berarti tanpa kemampuan jaringan.
- Satu API bukan klaster: `CreateFile` sendirian adalah noise.
- Hook Frida sebelum `Application.onCreate`, atau lupa `agent-browser close`, meninggalkan proses menggantung.
- Unhook `ntdll` sebelum patch ETW/AMSI memicu alarm lebih dulu.
- Emulasi firmware gagal hampir selalu karena NVRAM/nama antarmuka/node `/dev/`, bukan karena firmware "aman".
- Hash dihitung setelah artefak diubah → review fixity gagal.
- Diagram memuat fungsi yang belum terbukti → menyesatkan.
- Analisa Ghidra headless tanpa `-analysisTimeoutPerFile` bisa menggantung pada biner raksasa; set timeout dan ulangi.

## Verifikasi

- Ulangi perintah penentu 2×; keluaran harus sama.
- Jalankan kontrol negatif: input salah panjang / berkas non-target tidak boleh memberi tanda yang sama.
- Cocokkan laporan dengan keluaran yang benar-benar tercetak.
- `yaml_check.py --berkas SKILL.md` dan `skill_lint.py` bersih sebelum diserahkan.

## Rujukan

Kembar lama yang sudah digabung (isi di references, sumber diarsipkan):
`lama-apk-reverse.md`, `lama-radare2.md`, `lama-firmware-pentest.md`, `lama-pentest-tools.md`, `lama-browser-automation.md`, `lama-diagram-generator.md`, `lama-case-review.md`, `lama-edr-bypass-re.md`, `lama-go-rust-reverse.md`, `lama-reverse-browser-automation.md`, `lama-reverse-engineer-anything.md`

## Rujukan asli

- Lima berkas tahap di atas.
- `scripts/recon.sh` (triage radare2), `scripts/decode.sh` (APK), `scripts/extract_strings.py`, `scripts/pe_exports.py`, `scripts/review_case.py`, `scripts/render_diagram.py`.
- `parity.csv` — 11 sumber, tiap kapabilitas punya tujuan atau alasan DROPPED.
- `provenance.md`, `verification.md` — asal-usul dan bukti penggabungan.

## Sumber

- Ghidra 12.0 Change History (concolic execution, LiSA decompiler, Data Graph) — https://ghidradocs.com/12.0_PUBLIC/docs/ChangeHistory.html
- Ghidra releases (Ghidra 12.2, 22 Okt 2026) — https://github.com/NationalSecurityAgency/ghidra/releases
- Ghidriff: Ghidra binary diffing engine — https://clearbluejar.github.io/posts/ghidriff-ghidra-binary-diffing-engine
- Frida releases (17.32.1) — https://github.com/frida/frida/releases
- jadx releases (v1.5.7) — https://github.com/skylot/jadx/releases
