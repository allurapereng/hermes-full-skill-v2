# IDA Pro lewat MCP/HTTP

Server `idapro`, prefiks `idapro_*`, mode HTTP. Skrip pendukung ada di arsip
(`skills-arsip/merge-agentic-…/software-development__agentic-skills-ida-reverse/scripts/`) — salin ke
`scripts/` proyek sebelum dipakai, jangan panggil HTTP mentah untuk melewati kegagalan izin.

## Buka & sesi

```powershell
powershell -File scripts/start.ps1                     # OK:<n> = siap, keluar sendiri (tak memblokir)
powershell -File scripts/open.ps1 -Path "C:\target.exe" # OK:<file>:<session_id>
... -NoAutoAnalysis -TimeoutSeconds 600                 # berkas besar: tanpa auto-analisis, berbatas waktu
```

`open.ps1` menyalin berkas System32 ke temp dan memakai HTTP API (sebagian klien MCP menolak schema `open`).

## Kerja

1. `survey_binary(detail_level="minimal")` → arsitektur, entry, seksi, impor.
2. Cari anchor (string, impor, konstanta), baru telusuri xref.
3. Beri nama + komentar sambil jalan; `idb_save` berkala; `py_eval` untuk batch.
4. Konversi angka selalu lewat `idapro_int_convert`, jangan hitung manual.
5. `idb_list` / `idb_switch` / `idb_close` untuk banyak berkas; tutup sesi setelah selesai.

## Jebakan

- Nama server bertanda hubung merusak registrasi tool; pakai `idapro`.
- Tool 2.x bernama `idb_open`/`idb_list`/`idb_save` (bukan `idalib_*`); cek schema versi terpasang.
- Proses worker yatim menyisakan lock setelah timeout — `idb_list` dulu sebelum membuka ulang.
