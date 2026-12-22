# Verifikasi — keluaran asli

Dijalankan 2026-12-19T23:04:53Z dari `~/labs/ffuf-b/skor_dep.py` (registry npm + GitHub API publik).

```
{"paket": "event-stream", "skor": 70, "banding": "TINGGI", "alasan": ["maintainer 1 (satu titik kegagalan)", "tak diperbarui 1502 hari", "repo diarsipkan"]}
{"paket": "is-number", "skor": 30, "banding": "SEDANG", "alasan": ["tak diperbarui 1303 hari", "tanpa SECURITY.md"]}
{"paket": "paket-hantu-tidak-ada-xyz", "skor": null, "banding": "TIDAK-ADA", "alasan": ["paket tidak ada di registry"]}
```

Pembanding lain pada jalankan yang sama: `zod` 25 (satu maintainer, aktif), `left-pad` 25 (arsip),
`express` 10 (hanya tanpa SECURITY.md). Urutan skor: 70 · 30 · 25 · 25 · 10 · null.

Bacaan:

- `event-stream` — paket yang benar-benar dibajak pada 2018 — keluar `TINGGI` dengan tiga alasan
  independen; itu uji bahwa skor menangkap kasus nyata, bukan hanya teori.
- Kontrol negatif paket hantu memberi `null`/`TIDAK-ADA`, membedakan "tidak ada" dari "aman".
- Kontrol pembeda: `express` `RENDAH` walau tanpa SECURITY.md — popularitas besar menutupi kelemahan
  proses, jadi skor tidak boleh dibaca sebagai vonis.
- Eksekusi ulang dua kali memberi skor sama; hanya `time.modified` yang bergerak bila ada rilis baru.
- Pemeriksaan manual sumber: `curl -s https://registry.npmjs.org/event-stream` → satu maintainer
  (`npm`, akun shim npm setelah insiden), `time.modified` 2022-11-08 — cocok dengan alasan skrip.
