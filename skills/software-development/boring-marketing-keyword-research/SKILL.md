---
name: boring-marketing-keyword-research
description: 'Use when mapping search queries into topic families.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [seo, keyword-research, search-console, content, clustering]
    triggers: [keyword research, family topik, Search Console query, brief konten, peta topik]
    related_skills: [boring-marketing-site-audit, boring-marketing-ai-search, boring-marketing-creative]
---

# Boring marketing keyword research

## When to use

- Menyusun rencana kata kunci: memetakan query nyata ke family topik sebelum menulis konten.
- Memakai data Search Console (90 hari, dimensi query+page) untuk menemukan demand yang terlihat.
- Menentukan brief per topik: format konten, H2 berbentuk pertanyaan, jawaban 40–60 kata, `conversational_targets`.
- Refresh rencana lama: membedakan yang naik/turun/hilang tanpa membangun ulang.
- Bukan untuk: audit teknis crawl/index (`boring-marketing-site-audit`), menulis artikel jadi (`boring-marketing-creative`), atau iklan berbayar (`boring-marketing-meta-ads`).

## Alur kerja

1. **Seed demand** dari 6 sumber: Search-visible demand, apa yang dijual, masalah, hasil yang diberikan, positioning (`positioning#chosen-angle`), topik berdekatan (`audience#watering-holes`).
2. **Tarik data**: Search Console query+page 90 hari, autocomplete Google, cek `site:{domain}` untuk competitor (`competitors#competitor-profiles`).
3. **Klasifikasi family**: uji demand (ada volume/impresi?), market (bahasa pembeli, bukan bahasa internal), competitive (hasil tipis?), advantage (ada sudut orisinal?).
4. **Beri verdict** per family: NOW / NEXT / DROP; tulis alasan satu baris (contoh di bawah).
5. **Brief** untuk family NOW: `content_type` mengikuti format 5 hasil teratas, `zero_click_risk` HIGH/MED/LOW, `conversational_targets` 2–3, H2 berbentuk pertanyaan, `must_include` memuat advantage + answer blocks.
6. **Simpan** ke `./brand/keyword-plan.md`, lalu serahkan ke skill penulis.

## Perintah nyata

```bash
# Search Console: query+page, 90 hari, 5000 baris
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" \
  -H "x-goog-user-project: <your-project-id>" \
  -H "Content-Type: application/json" \
  "https://searchconsole.googleapis.com/webmasters/v3/sites/{encoded-siteUrl}/searchAnalytics/query" \
  -d '{"startDate":"<90d ago>","endDate":"<today>","dimensions":["query","page"],"rowLimit":5000}'

# autocomplete (tanpa API key)
curl -s "https://suggestqueries.google.com/complete/search?client=firefox&q=proposal+software"

# helper lokal
python3 ${HERMES_SKILL_DIR}/scripts/suggest.py --help
python3 ${HERMES_SKILL_DIR}/scripts/suggest.py "proposal software"
```

```text
Family: Proposal Methodology (the founder's own framework)
demand FAIL: 3 autocomplete completions, no Search Console impressions, no AI-native questions found
market FAIL: product-centric; the market searches "how to write a proposal"
competitive PASS: thin results, trivially, because nobody searches it
advantage YES: original framework
VERDICT: DROP as a family. Fold the framework into "how to write a proposal" as its angle.
```

## Aturan kerja

- **Full research** (belum ada `./brand/keyword-plan.md`): semua fase.
- **Briefs only** (pengguna menyebut keyword-nya): Quick Mode — lompat ke Rung 3 untuk topik itu.
- **Refresh** (plan sudah ada): jalankan ulang Rung 2 hanya untuk family NOW/NEXT, diff dengan plan lama, simpan versi lama, ringkas yang bergerak. Jangan rebuild kecuali diminta.
- `zero_click_risk` HIGH berarti AI Overview menjawab penuh (definisi/fakta singkat) sehingga klik jarang terjadi.
- `content_gap` harus spesifik ("tidak ada hasil yang menunjukkan angka nyata dari proyek selesai"), bukan "bisa lebih lengkap".
- Format konten mengikuti hasil: bila 5 teratas semuanya perbandingan, panduan panjang tidak akan merangking.
- Pertanyaan jadi H2 dalam bentuk pertanyaannya; buka dengan jawaban langsung 40–60 kata.

## Jebakan

- Family yang "competitive PASS" karena tidak ada yang mencarinya — itu demand FAIL, bukan peluang (lihat contoh VERDICT di atas).
- Menulis keyword dari nama produk internal, bukan kata yang diketik pembeli.
- Menebak volume tanpa Search Console/autocomplete; tandai `[belum terverifikasi]` bila tidak ada data.
- Refresh membangun ulang seluruh rencana → kehilangan riwayat; diff dulu, versikan yang lama.
- `content_gap` kabur ("kurang lengkap") tidak bisa dijadikan brief; harus bisa ditunjuk hasilnya.
- Menganggap 1 keyword = 1 artikel; family adalah unit perencanaan, bukan query tunggal.

## Verifikasi

- `scripts/suggest.py` pada satu contoh keluar 0 dan mengeluarkan data nyata (bukan placeholder).
- Respons Search Console tersimpan dan jumlah barisnya masuk akal (0 baris = properti/izin salah, bukan "tidak ada demand").
- Uji satu family dengan demand nol → harus muncul VERDICT DROP, bukan dipaksakan NOW.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developers.google.com/webmaster-tools/v1/searchanalytics/query
- https://support.google.com/webmasters/answer/7576553
- https://developers.google.com/search/docs/appearance/ai-overviews
- https://ahrefs.com/blog/keyword-research/

## Rujukan

- references/asli.md
- references/coverage-map.md
- references/facts.md
- references/topic-plays.md
- scripts/suggest.py
