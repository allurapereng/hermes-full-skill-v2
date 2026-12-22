---
name: content-creator
description: "Use when drafting brand-voiced blog and social copy."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Content Creator

Menyusun konten audiens-spesifik (blog, sosial, kalender) dengan contoh brand yang diberikan,
diagnostik teks lokal, dan template channel yang bisa disesuaikan. Dua skrip opsional (stdlib Python)
hanya membaca file dalam direktori kerja dan mencetak diagnosa; tidak memanggil layanan analitik.

## When to Use

- Menulis blog post, thread/post sosial, atau menyusun kalender konten mingguan/bulanan.
- Menetapkan "brand voice" baru (archetype, 3–5 tone attribute) lalu menerapkannya konsisten.
- Mengoptimasi draf: struktur heading, meta description, keyword intent, panjang per platform.
- Bukan untuk: riset pasar/positioning (pakai `market-research` atau `competitive-platform-analysis`); bukan untuk menulis script video/voice-over (pakai `youtube-content`); bukan untuk auto-publish atau menjadwalkan tanpa izin user.

## Input yang perlu diminta

Audiens, tujuan, channel, klaim yang disetujui + sumbernya, contoh brand yang sudah ada, dan
next action yang diinginkan. Jangan mengarang riset audiens atau volume pencarian.
Drafting tidak mengizinkan publishing, mengirim, atau menjadwalkan.

## Alur kerja

### A. Brand voice (sekali per brand)
1. `python scripts/brand_voice_analyzer.py existing_content.txt` — catat fitur leksikal kasar
   (kata umum, panjang kalimat, rasio). Ini hanya petunjuk, bukan definisi voice.
2. Baca `references/brand_guidelines.md`: pilih primary + secondary archetype, lalu 3–5 tone attribute.
3. Tulis 3 sample pendek dengan voice itu; bandingkan manual dengan contoh brand yang disetujui.
4. Dokumentasikan archetype + atribut di brand guidelines; pakai analyzer hanya untuk cek leksikal.

### B. Blog post
1. Tentukan pertanyaan pembaca + search intent dari riset nyata; catat pertanyaan terkait yang harus dijawab.
2. Pilih template di `references/content_frameworks.md`.
3. Tulis: judul deskriptif, heading terstruktur, istilah pembaca secara natural, detail cukup untuk menjawab.
4. Optimasi: `python scripts/seo_optimizer.py blog_post.md "primary keyword" "secondary,keywords,list"`.
5. Review saran terhadap audiens & halaman nyata; terapkan: buang repetisi yang mengganggu kejelasan,
   rapikan heading, tambah internal/external link, tulis meta description.
   Tidak ada angka kata universal dan jangan kejar "keyword density".

### C. Sosial
1. Pilih platform dari audiens; baca `references/social_media_optimization.md`.
2. Adaptasi dari blog/core message memakai matriks repurposing di `references/content_frameworks.md`.
3. Cek panjang, posting time (untuk diuji, bukan fakta), dimensi gambar.
4. Jadwalkan dengan `assets/content_calendar_template.md` (salin ke file kerja).

## Perintah nyata

```bash
# Analisis voice (input harus di dalam cwd, UTF-8, <=1 MiB)
python scripts/brand_voice_analyzer.py existing_content.txt

# Optimasi SEO (file, keyword utama, keyword sekunder opsional)
python scripts/seo_optimizer.py blog_post.md "primary keyword" "secondary,keywords,list"

# Kalender bulanan
cp assets/content_calendar_template.md this_month_calendar.md

# Cek cepat struktur & panjang sebelum publish
python - <<'PY'
import re, sys
t = open(sys.argv[1]).read()
print("words:", len(t.split()), "h2:", len(re.findall(r'(?m)^## ', t)))
print("title:", re.search(r'(?m)^# (.+)$', t).group(1) if re.search(r'(?m)^# (.+)$', t) else "MISSING")
PY
```

## Jebakan

- **Analyzer = leksikal, bukan semantik.** Jangan menyimpulkan "voice sudah tepat" dari skor;
  bandingkan manual dengan contoh yang disetujui.
- **`seo_optimizer.py` bisa menyarankan density**; jangan dituruti mentah — prioritas kejelasan dan intent.
- **Path di luar cwd ditolak** (input >1 MiB juga); salin file ke folder kerja dulu.
- **Jangan mengarang statistik/volume pencarian/klaim produk**; tandai klaim yang butuh sumber.
- **Jangan pakai template sosial untuk blog** atau sebaliknya; panjang dan hook berbeda.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Script mengharapkan Python 3 standar; tidak butuh paket eksternal tetapi butuh file UTF-8.

## Rujukan

- references/asli.md
- references/brand_guidelines.md
- references/content_frameworks.md
- references/social_media_optimization.md
- scripts/brand_voice_analyzer.py
- scripts/seo_optimizer.py
- assets/content_calendar_template.md

## Verifikasi

- Jalankan `scripts/brand_voice_analyzer.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Baca ulang draf: setiap heading menjawab pertanyaan pembaca; tidak ada klaim tanpa sumber.

## Sumber

- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/appearance/title-link
- https://github.com/anthropics/skills
