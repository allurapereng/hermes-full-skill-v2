# Ghidra cepat

| Aksi | Pintasan / lokasi (default) |
|------|-----------------------------|
| Decompile | klik dua kali fungsi → Decompile |
| Rename | `L` |
| Tambah komentar | `;` |
| Xrefs | klik kanan → References |
| Cari string | Search → For Strings |
| Jalankan script | Window → Script Manager |

## Headless

```bash
support/analyzeHeadless <projdir> <projname> \
  -import sample.bin -postScript ExportDecomp.java -scriptPath /path/scripts
```

- `-process` menjalankan ulang script pada program yang sudah ada di project.
- `-noanalysis` melewati auto-analysis (mis. hanya ekspor).
- `-deleteProject` menghapus project setelah selesai.
- Versi Ghidra 12.x mendukung PyGhidra (script CPython 3).

Dokumentasi: `analyzeHeadlessREADME.md` di repo Ghidra.
