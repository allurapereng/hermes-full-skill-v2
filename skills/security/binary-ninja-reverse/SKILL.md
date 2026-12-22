---
name: binary-ninja-reverse
description: "Use when membedah biner di Binary Ninja (HLIL/MLIL)."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse, binary-ninja, hlil, mlil]
triggers:
  - "analisis biner dengan Binary Ninja"
  - "dekompilasi / baca HLIL-MLIL fungsi"
  - "cross-check hasil IDA atau Ghidra"
dependencies: [binaryninja (lisensi), python3, jq]
metadata:
  hermes:
    category: security
    tags: [reverse, binaryninja, decompiler]
    related_skills: [ghidra-reverse, ida-reverse, hx-m-reverse-suite]
---

# Binary Ninja reverse engineering

## When to Use

- Binary Ninja tersedia (lisensi Vector 35) dan operator memilihnya.
- Perlu IL bertingkat: HLIL untuk logika, MLIL SSA untuk aliran data, LLIL untuk perilaku instruksi.
- Hasil IDA/Ghidra perlu pembanding independen sebelum dijadikan klaim.
- Bukan untuk: biner .NET (pakai `dotnet-reverse`); firmware/APK (pakai `re-charter` atau `hardware-security`); dekompilasi headless tanpa lisensi (pakai `ghidra-reverse`).

Use Binary Ninja when the user explicitly selects it, when its ILs materially help data-flow analysis, or when IDA/Ghidra/radare2 results need an independent cross-check.

## Start safely

1. Confirm the repository case scope is ready before acting on a target.
2. Check `skills/tool-index.md` for `binaryninja`; Binary Ninja is commercial software and must be installed manually with a valid Vector 35 license.
3. Work on a copy when applying patches or saving database changes.
4. Record imports/exports, entry points, architecture, and file hash before promoting findings.

## Choose the integration

- **GUI or Python API:** preferred when Binary Ninja is already open or the user wants direct interactive analysis.
- **Community MCP bridge:** use only when explicitly requested and after reviewing the third-party plugin boundary. Keep the Binary Ninja HTTP listener on `127.0.0.1:9009`; do not enable network exposure by default.
- **Fallback:** use `ghidra-reverse`, `ida-reverse`, or `radare2` when Binary Ninja is unavailable or its license/API cannot open the target.

The reviewed community integration is [`fosdickio/binary_ninja_mcp`](https://github.com/fosdickio/binary_ninja_mcp), GPL-3.0, plugin metadata version `1.1.0`, minimum Binary Ninja build `4000`. The repository is not an official Vector 35 component. This skill was checked against commit `8c5134ee46e2bf44f9a4d846bd971c3e39b3e306` on 2026-09-03.

Install the Binary Ninja side through its Plugin Manager or from the reviewed source. For the MCP stdio bridge, pin the published bridge version rather than using an unbounded package:

```text
npx -y binary-ninja-mcp@1.0.0 --host 127.0.0.1 --port 9009
```

Register that command only in the MCP client the user selected. The bridge is not ready until Binary Ninja is running, a binary is open, and the localhost plugin endpoint responds.

## Analysis workflow

1. Enumerate open binaries and select the intended view.
2. Capture binary status, entry points, segments, imports, exports, and representative strings.
3. Follow call sites and cross-references before interpreting a function in isolation.
4. Use HLIL for readable logic, MLIL SSA for data flow, and LLIL/disassembly when lifting loses instruction-level behavior.
5. Apply names, comments, and types incrementally; keep the original addresses in evidence.
6. Treat byte patches, prototype changes, and saved-file writes as mutations. Perform them only when requested and preserve the original artifact.
7. Cross-check high-impact conclusions with a second evidence source or another disassembler.

Useful MCP capability families include binary/view selection, `list_imports`, `list_exports`, `list_strings`, `decompile_function`, `get_il`, callers/callees, cross-references, types, comments, renames, and byte patching. Discover the live tool list instead of assuming every upstream function is present.

## Output

Report concrete addresses, function names, IL level, supporting strings/imports, confidence, and reproduction steps. Keep the Evidence → Finding → Path chain used by the rest of the repository.

## Perintah kunci

1. Cek versi API dan buka biner via Python

```bash
python3 - <<'PY'
import binaryninja
print(binaryninja.core_version())
bv = binaryninja.load('/tmp/target')
for f in bv.functions[:3]:
    print(hex(f.start), f.name, len(list(f.hlil)) if f.hlil else 0)
PY
```

2. Daftar impor dan string yang mencurigakan

```bash
python3 - <<'PY'
import binaryninja
bv = binaryninja.load('/tmp/target')
print([s for s in bv.get_strings() if b'pass' in s.value or b'fail' in s.value][:10])
PY
```

3. Cek endpoint MCP lokal sebelum dipakai

```bash
curl -s -m 2 http://127.0.0.1:9009/ | head -5
```

## Jebakan

- **API core tidak punya `decompile_function`.** Di Python API Binary Ninja, dekompilasi dibaca lewat `Function.hlil` / `HighLevelILFunction`; fungsi bernama `decompile_function` hanya ada di jembatan MCP komunitas. Jangan tulis skrip yang memanggilnya seolah API resmi.
- **Versi API berubah**: referensi yang dibuka 2026-12-21 adalah API 6.0.10905 (lihat judul halaman). Periksa `binaryninja.core_version()` sebelum mengandalkan nama method.
- **Harga IL**: HLIL mempermudah logika tetapi bisa menghilangkan detail (flag, lebar operand); turun ke MLIL SSA/LLIL untuk instruksi.
- **MCP komunitas** (`fosdickio/binary_ninja_mcp`, GPL-3.0) bukan komponen resmi Vector 35; listener default `127.0.0.1:9009`, jangan diekspos.

## Kriteria selesai

- [ ] Temuan menyebut alamat, nama fungsi, level IL, string/impor pendukung, dan langkah reproduksi.
- [ ] Klaim dampak tinggi dicek dengan sumber bukti kedua (IL lain atau disassembler lain).
- [ ] Patch byte dan perubahan nama disimpan di salinan; biner asli utuh dan hash tercatat.
- [ ] Daftar tool MCP yang dipakai diambil dari live list, bukan diasumsikan.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://api.binary.ninja/ — Python API Reference v6.0.10905 (judul halaman).
- https://api.binary.ninja/binaryninja.binaryview-module.html — `BinaryView.get_function_at`, `hlil_functions`/`mlil_functions`; tidak ada `decompile`.
- https://github.com/Vector35/binaryninja-api — Repo resmi Vector 35: python API, examples, issue tracker.
