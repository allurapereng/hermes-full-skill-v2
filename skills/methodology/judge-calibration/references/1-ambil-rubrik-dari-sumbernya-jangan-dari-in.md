## 1. Ambil rubrik dari sumbernya, jangan dari ingatan

`rubric_to_checks.py` membaca RULES dan mengeluarkan empat bagian: gerbang keras,
kriteria juri (berurut), mekanik skor, dan checklist.

```bash
rubric_to_checks.py ~/makefun/kit-best-cooking-game-20261125-0137
# 5 baris gerbang · 5 kriteria · 4 baris mekanik
```

Contoh keluaran nyata (kit game, 30 Nov 2026):

| Gerbang | Isi |
|---|---|
| `game_files` | ≤ 993 berkas/direktori, ≤ 48 MiB, path ≤ 1.000 byte, `index.html` ≤ 1 MiB |
| `references` | semua rujukan `data:` URI atau berkas di dalam `game/`, tanpa jaringan |
| `screenshots` | 3–4 gambar, masing-masing **≤ 256 KiB**, PNG/JPEG utuh |
| `dossier_matches` | `dossier.json` byte-identik dengan `buildDossier`, ≤ 1,5 MiB |
| `js_parses` | setiap `.js`/`.mjs` parse sebagai ES module (tidak menentukan validitas) |

Lima kriteria juri (urut, **yang pertama berbeda menang**): (1) game masak yang
lengkap terlihat di tangkapan layar, (2) keseruan & kedalaman, (3) rasa & polesan,
(4) rupa & orisinalitas, (5) struktur berkas.

