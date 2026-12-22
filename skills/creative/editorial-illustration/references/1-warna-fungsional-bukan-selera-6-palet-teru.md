## 1. Warna: fungsional, bukan selera (6 palet teruji kontras)

ACCENT dipilih dari **nada berita hari itu**, bukan disukai mata. Alat: `tools/palet_pustaka.py`
(`pilih_palet(topik_list)`, `kontras(a,b)`, `--uji`).

| nada | palet | accent | kapan |
|---|---|---|---|
| perang/konflik/protes | `merah-berita` | `#B02028` | strike, protest |
| ekonomi/iklim/kesehatan | `hijau-hutan` | `#2F5B4F` | economy, climate, health |
| politik/dagang/teknologi | `biru-dongker` | `#25407A` | politics, trade, tech |
| minyak/migrasi | `amber` | `#9A5A09` | oil, migration |
| budaya | `ungu` | `#5B3A72` | culture |
| default | `terakota` | `#B44A28` | court, lain-lain |

Ambang yang WAJIB lolos (diukur `kontras()`, bukan dikira): ink/paper ≥7 · accent/paper ≥4,5 · muted/paper ≥3,5.
Status 26 Nov 2026: **6/6 palet lolos**. Catatan: terakota awal `#C0512F` hanya 4,41 → digelapkan ke `#B44A28` (4,97).

Aturan pakai: satu aksen per halaman · aksen hanya untuk SATU jenis elemen (label region ATAU ikon, jangan dua-duanya) ·
label di atas aksen memakai paper (bukan ink) · teks ≥12 px wajib ≥4,5:1.

