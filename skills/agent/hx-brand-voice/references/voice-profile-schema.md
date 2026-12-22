# VOICE PROFILE — schema

Blok yang ditempel ke konteks tugas. Jaga ≤ 250 kata; angka harus berasal dari sampel nyata.

```yaml
VOICE PROFILE
source_set: "5-20 tulisan, jenis: X post | artikel | email | docs"
rhythm:
  median_words_per_sentence: 14
  p90_words_per_sentence: 31
compression: "padat | sedang | eksplanatif"
capitalization: "konvensional | lowercase sengaja (alasan)"
parentheticals: "kualifikasi singkat | jarang | tidak pernah"
questions: "0 per 500 kata | retoris (jarang)"
claim_sharpness: "blunt | terukur | hati-hati"
evidence_use: "angka + mekanisme + receipt | narasi saja"
transitions: "dipendekkan | eksplisit | tanpa penghubung"
never_does:
  - "bait pertanyaan"
  - "excited to share"
  - "kalimat pembuka meta tentang dirinya"
do_examples:
  - "..."
dont_examples:
  - "..."
confidence: "tinggi (n=12) | sedang (n=6) | rendah (n=3)"
```

Aturan pakai:

- `confidence` wajib ikut; `rendah` berarti profil hanya hipotesis, jangan dikunci.
- `never_does` minimal 3 butir dan diambil dari sampel (bukan daftar generik).
- `do_examples`/`dont_examples` satu kalimat pendek, cukup untuk kalibrasi.
- Pisahkan `public launch voice` dan `private working voice` sebagai dua blok bila sampel terbelah.
- Perbarui blok hanya dengan sampel baru; jangan menambah aturan dari selera.
