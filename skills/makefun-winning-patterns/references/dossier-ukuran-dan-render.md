# Dossier: ukuran, keterbacaan, dan pipeline render

Dipakai untuk bounty `program/v1` (radar/backtest) yang dinilai dari `dossier.json`
(3–4 screenshot + teks sumber dashboard). Semua angka di bawah adalah batas gate, bukan saran.

## Batas keras

| hal | batas | catatan |
|---|---|---|
| `dossier.json` | ≤ 1,5 MiB | byte-for-byte hasil `buildDossier` |
| teks sumber dashboard | ≤ 65.536 byte (framing ±270) | file pertama yang tidak muat **dipotong**; juri membaca sumber terpotong |
| screenshot | 3–4 gambar, tiap ≤ 512 KiB | PNG/JPEG utuh |
| dimensi screenshot | sisi panjang ≤ 1440, sisi pendek ≥ 800 | gate menolak di luar ini |
| `board.json` | 100–4.000 baris, ≤ 8 MiB, rank 1..N unik | baris harus dari snapshot |

Ukur sebelum menambah apa pun:

```
python3 tools/dashboard-bytes.py          # sumber dashboard + sisa ruang di bawah 65.536
python3 -c "import os;print(os.path.getsize('out/dossier.json'))"
```

## Keputusan ukuran (jangan salah arah)

Tie-break resmi: **playoff games → dossier lebih kecil → pengiriman lebih awal**. Byte hanya menentukan
saat skor **seri**. Papan token-radar menunjukkan peringkat 4 dengan dossier terkecil (578 KB) justru
**skor lebih rendah** (964.424 vs 966.767). Maka:

- Turunkan byte sampai **di bawah pesaing yang skornya setara**, lalu berhenti.
- Jangan pernah menukar keterbacaan (teks 12 px yang kabur) demi tie-break; juri menilai gambar secara langsung.
- Kalau teks sumber dashboard sudah >99% dari 65.536, **jangan menambah prosa** — sumber akan terpotong dan
yang dibaca juri justru versi tidak lengkap. Tambah nilai lewat keterbacaan & konsistensi, bukan paragraf baru.

## Resep render yang lolos gate

Alur wajib (urutan ini, bukan sebaliknya): **build → render screenshot → build ulang → audit**.
Build terakhir perlu karena dossier menyalin screenshot yang baru dibuat.

```
MAKEFUN_OUTPUT_DIR=out node main.ts --input <kit>/input/snapshot.json   # --input wajib
python3 -m http.server 8791 --directory out                              # dijalankan sebagai background
python3 tools/render-screenshots.py
MAKEFUN_OUTPUT_DIR=out node main.ts --input <kit>/input/snapshot.json
```

- `render-screenshots.py` menulis ke **`screenshots/` di root repo**; `main.ts` yang menyalinnya ke
  `out/screenshots/`. Kalau build terakhir dilewatkan, `out/` tetap memakai gambar lama (ukuran tidak berubah,
  dossier tetap besar) walau skrip render melaporkan byte baru.
- Band byte diatur konstanta `BAND`/`TARGET` di skrip render; skrip memilih kualitas JPEG agar masuk band.
  Band 232–258 KB/shot (lebar 1200 px, tinggi ±1156) memberi dossier ±1,05 MB dengan teks masih tajam.
- **Tangkapan elemen (panel detail) bisa melewati batas 1440**: panel tumbuh lebih tinggi saat lebar diturunkan
  (mis. 1128×1556). Tangkapan elemen tidak mengikuti viewport, jadi setelah render wajib ada langkah
  `fit_long_side(path, 1440)` yang mengecilkan gambar **lalu memilih ulang kualitas JPEG ke band yang sama** —
  tanpa langkah kedua, hasil resize jatuh di 500+ KB dan gate menolak.
- Verifikasi tiap shot: ukuran, `long side ≤1440`, `short side ≥800`, dan bingkai berakhir tepat di batas baris
  (tidak ada baris separuh di lipatan).

## Gate halaman sebelum submit

```
python3 tools/verify-page.py out    # cek DOM: tabel, filter, fokus pencarian, bar, panel detail
bash tools/audit.sh                 # gate 7/7 + entry + sensitivity + reasoning
makefun check --kit . --repo <repo> --transcripts <bundle>   # 15/0 target
```

Kalau salah satu jebol, jangan kirim: yang gagal di lokal hampir selalu gagal di server.
