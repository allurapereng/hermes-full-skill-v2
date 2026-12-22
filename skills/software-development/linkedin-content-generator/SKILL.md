---
name: linkedin-content-generator
description: 'Use when drafting LinkedIn posts or carousels.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Linkedin content generator

## When to Use

- Pengguna butuh **post LinkedIn siap tempel** dengan hook, struktur, CTA, dan hashtag yang SEO-friendly.
- Pengguna minta **carousel multi-slide** (LinkedIn Documents), **newsletter** panjang, atau **kalender konten** satu bulan dengan variasi format.
- Pengguna ingin konten yang menyesuaikan suara pribadi dari feedback yang disimpan per proyek.
- Pengguna bekerja di niche apa pun (AI, SaaS, marketing, finance, healthcare) dan menyebut salah satu format di atas.
- Bukan untuk: crosspost ke banyak platform sekaligus (pakai `crosspost`), artikel blog/SEO panjang (pakai `content-creator`), atau posting langsung ke API LinkedIn (skill ini hanya membangun prompt).

## Alur

Pasangan struktur yang dihasilkan tiap skrip:

- Post: Hook 2 baris (memicu "see more") → context/problem 2–3 kalimat → core value (list maks 7) → key takeaway → CTA spesifik → 3–5 hashtag.
- Newsletter: H1 SEO → opening hook → body H2 → 3–5 takeaways → satu action step → pertanyaan engagement.
- Carousel: cover (≤8 kata) → slide isi sesuai gaya → slide CTA + caption terpisah.
- Calendar: tabel `# | Day | Format | Topic | Hook | CTA`, aturan variasi format, tema bulanan, 5 keyword.

## Aturan kerja

- Line 1 harus scroll-stopping (klaim berani, stat mengejutkan, pertanyaan provokatif).
- Line 2 pattern interrupt yang mendorong "see more".
- Opener terlarang: `"In today's..."`, `"I am excited to..."`, `"Happy to share..."`.
- Maksimal 2 kalimat per paragraf; line break agresif; bold hanya untuk poin kritis.
- Target reading level: Grade 8 atau lebih rendah.
- 1 broad + 2 niche + 1–2 community hashtag — **total tidak lebih dari 5**.
- Pilih audiens dan niche untuk draf ini; simpan feedback hanya untuk proyek yang dipilih.
- Untuk sprint konten, jalankan `generate_calendar.py` dulu; campur gaya carousel (listicle, myth-busting, framework).
- Uji tone `controversial` hanya pada topik dengan pendirian yang bisa dipertahankan.
- Jangan memasukkan data klien privat ke prompt atau catatan tersimpan.

## Perintah nyata

```bash
# Post
python3 scripts/generate_post.py --topic "AI agents in onboarding" --niche "AI" \
  --tone educational --style list-based

# Carousel (slide di-clamp 3..12; gaya: how-to|listicle|myth-busting|framework|story-arc)
python3 scripts/generate_carousel.py --topic "RAG myths" --niche "AI" \
  --slides 7 --style myth-busting

# Newsletter (short|medium|long)
python3 scripts/generate_newsletter.py --topic "Evals that matter" --niche "AI" \
  --title "Evals that matter" --length medium

# Kalender (days 1..366; goal awareness|engagement|leads|authority|growth)
python3 scripts/generate_calendar.py --niche "AI" --days 30 \
  --frequency "3 times a week" --goal growth

# Memory proyek (opsional): path absolut .md, di luar folder skill, mode 0600, maks 64 KiB
export LINKEDIN_CONTENT_MEMORY="$HOME/private/project-a/linkedin.md"
python3 scripts/memory_manager.py add --id sample --feedback "Prefer short paragraphs."
```

Skrip mencetak **prompt**, bukan post final: jalankan prompt itu ke model untuk menghasilkan teks siap tempel. Install dari rilis:

```bash
gh skill install sickn33/agentic-awesome-skills linkedin-content-generator \
  --agent claude-code --scope user --pin "${REVIEWED_TAG:?Set verified release}"
```

## Jebakan

- Hashtag **hard limit 5** — lebih dari itu melanggar aturan dan menurunkan jangkauan.
- `generate_post.py` mewajibkan `--topic` dan `--niche`; `--tone` default `professional`, `--style` default `list-based`.
- `--slides` di luar 3–12 akan di-clamp, bukan error — jangan kira angkanya dipakai apa adanya.
- `--days` di luar 1–366 ditolak `parser.error`; `--goal` hanya pilihan yang terdaftar.
- `generate_calendar.py` memakai aturan tetap: tidak ada format sama dua hari berturut, per 4 post 2 edukasi/1 personal/1 opini, minimal 2 poll/bulan.
- Memory manager menolak path relatif, ekstensi non-`.md`, parent traversal, file shared/ber-link, atau lokasi di dalam folder skill; file harus mode 0600 dan punya header `<!-- linkedin-content-generator v1 -->`.
- Jangan mengklaim post sudah dipublikasikan — skill ini tidak memanggil API LinkedIn.

## Verifikasi

- Setiap skrip keluar dengan exit 0 dan prompt berisi `<TASK>` serta struktur yang diminta.
- Jalankan `generate_calendar.py` 2× dengan argumen sama; output harus identik.
- Uji argumen salah (`--days 0`): harus gagal dengan pesan, bukan default diam-diam.
- Untuk memory: `memory_manager.py add` lalu `memory_manager.py read`; `clear --confirm` mereset ke template. Pastikan feedback tersimpan.

## Rujukan

- references/asli.md
- scripts/generate_calendar.py
- scripts/generate_carousel.py
- scripts/generate_newsletter.py
- scripts/generate_post.py
- scripts/memory.md
- scripts/memory_manager.py
- scripts/utils.py

## Sumber

- https://github.com/sickn33/agentic-awesome-skills — repo asal skill dan rilis yang dipasang lewat `gh skill install`.
- https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api — batas dan bentuk post LinkedIn (API share).
- https://developer.linkedin.com/ — portal developer LinkedIn (Share on LinkedIn, Community Management API).
