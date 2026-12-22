---
name: news-sentiment-engine
description: "Use when briefing AI/tech news with sentiment and impact."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [news, rss, sentiment, briefing, ai, tech, dedupe]
triggers: ["daily AI news briefing from RSS", "rank today's tech news by impact", "summarize multiple RSS feeds with sentiment", "dedupe news coverage across sources", "weekly industry change digest"]
metadata:
  hermes:
    category: software-development
---

# News sentiment engine

Kumpulkan berita AI/teknologi dari 4+ RSS feed, deduplikasi lintas sumber, ranking berdasarkan
dampak, lalu buat briefing terstruktur dengan tag sentimen. Sentimen dan skor dampak adalah alat
bantu briefing — bukan analisis pasar/kebijakan yang otoritatif.

## When to use

- Menyiapkan briefing berita AI atau teknologi yang ringkas dari beberapa sumber RSS.
- Butuh ringkasan artikel terurut dengan sentimen, tag industri, dan skor dampak.
- Memantau perubahan industri: peluncuran produk, kebijakan, pergeseran infrastruktur.
- Deduplikasi liputan yang tumpang tindih sebelum menulis briefing harian/mingguan.
- Bukan untuk: berita umum non-tek, riset mendalam satu isu (pakai `deep-research`), atau
  trading/investasi atas dasar sinyal ini.

## Alur kerja

1. Ambil feed: TechCrunch, The Verge, Ars Technica, Hacker News (bisa ditambah).
2. Normalisasi tiap item: title, source, url, published date.
3. Deduplikasi: URL kanonik + kemiripan judul (token overlap) — simpan satu, catat sumber lain.
4. Ranking: dampak industri, tren teknologi, perubahan kebijakan.
5. Untuk tiap item: ringkasan 2–3 kalimat, tag industri, sentimen (Positive/Negative/Neutral),
   impact 1–5, satu kalimat komentar yang jelas dipisah sebagai inferensi.
6. Verifikasi judul/URL ke artikel asli sebelum masuk briefing.
7. Keluarkan kartu briefing terstruktur.

## Perintah nyata

```sh
# ambil feed mentah
curl -sL https://techcrunch.com/feed/ | head -c 500
curl -sL https://www.theverge.com/rss/index.xml | head -c 500
curl -sL https://feeds.arstechnica.com/arstechnica/index | head -c 500
curl -sL https://news.ycombinator.com/rss | head -c 500

# news-engine (opsional, butuh ANTHROPIC_API_KEY di file kredensial gitignored)
git clone https://github.com/tellmefrankie/news-engine
cd news-engine
pnpm install --ignore-scripts
pnpm dev -- --collect-only
```

Format briefing:

```
Illustrative briefing format — not a news claim

1. [Verified article title]
   Source: [publisher and direct URL] | Published: [date] | Event: [date]
   Tags: [relevant topics]
   Sentiment: [interpretation with uncertainty]
   Summary: [source-supported facts]
   Commentary: [clearly labeled inference and evidence]
```

## Aturan kerja

- 4+ RSS feed; dedupe lintas sumber; rank berdasarkan importance.
- Output: kartu briefing terformat (title+source+date, summary 2–3 kalimat, tag, sentimen,
  impact 1–5, komentar 1 kalimat).
- RSS bisa lag, hilang, throttle, atau menduplikasi liputan sindikasi.
- Setup contoh menjalankan kode pihak ketiga; tinjau repo dan env var sebelum dipakai.
- Cross-check klaim dengan artikel asli sebelum publikasi atau keputusan investasi.

## Jebakan

- Feed lambat/hilang bukan berarti tidak ada berita; sebutkan sumber yang gagal diambil.
- Judul sindikasi berbeda untuk berita sama → dedupe dengan URL + kemiripan judul, bukan judul persis.
- Sentimen dari judul bisa menyesatkan; baca isi sebelum memberi label.
- Skor 1–5 subjektif; jelaskan kriteria di catatan, jangan disajikan sebagai fakta.
- `pnpm install` menjalankan script; `--ignore-scripts` menahan postinstall yang tak perlu.
- Tanggal RSS bisa zona waktu berbeda; normalisasi ke UTC sebelum mengurutkan.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Setiap item briefing punya URL yang bisa dibuka dan tanggal yang konsisten.
- Uji satu kasus sah dan satu kasus salah (duplikat harus terdedupe).
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- [tellmefrankie/news-engine](https://github.com/tellmefrankie/news-engine)
- [TechCrunch RSS](https://techcrunch.com/feed/)
- [The Verge RSS](https://www.theverge.com/rss/index.xml)
- [Ars Technica RSS](https://feeds.arstechnica.com/arstechnica/index)
