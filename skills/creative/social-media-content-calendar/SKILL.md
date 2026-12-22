---
name: social-media-content-calendar
description: "Use when planning multi-platform social campaigns."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Social Media Content Calendar

Plan a concrete calendar across selected social platforms. This skill owns campaign structure, post briefs, channel adaptation, approvals, and publishing verification; platform skills such as `xurl` own API commands. For platforms without a connector, the verified handoff ends at approved drafts for the user's scheduler — say so rather than claiming publication.

## When to Use

- "Build next month's social calendar."
- "Turn this launch into posts for X, LinkedIn, Instagram, and TikTok."
- "Draft and schedule a campaign."
- "Repurpose these articles/videos into social content."
- "Kami mau kadens 3×/minggu selama 6 minggu, susun brief per kanal."

Don't use for: single one-off posts (use the platform skill directly).

Bukan untuk: satu postingan tunggal (`xurl`, `instagram`, `threads`); riset topik (`deep-research`); produksi visual saja (`baoyu-infographic`); brand voice dari nol (`hx-brand-voice`).

## Prasyarat

- Satu berkas kerja kalender: `calendar.csv` dengan kolom minimal `date,platform,theme,hook,status,owner,metric,link`.
- Zona waktu eksplisit (mis. `2026-11-03T09:00+07:00`); jangan campur UTC dan lokal.
- Akun/izin publikasi jelas: siapa yang boleh menekan "publish".
- Untuk slot yang benar-benar dipublikasikan: platform skill (`xurl` untuk X) sudah terautentikasi.

## Procedure

### 1. Define campaign constraints

Record objective, audience, offer/message, platforms, date range, cadence, voice, mandatory/prohibited claims, links, tracking convention, localization, and approval/publishing authority. Done when each proposed post has a clear business purpose.

### 2. Inventory source material

Collect verified product facts, launches, articles, media, testimonials with permission, brand assets, and key dates using `read_file` and `web_extract`. Mark claim owners and expiration. Done when unsupported claims and missing assets are visible.

### 3. Build themes and calendar slots

Create a balanced mix such as education, proof, product, community, event, behind-the-scenes, and conversation. Account for platform cadence and campaign milestones. Done when dates, platforms, themes, and objectives form a coherent calendar rather than duplicate cross-posts.

### 4. Write platform-specific briefs

For each post specify hook, core message, format, copy length, CTA, link, asset dimensions/content, accessibility text, tags/mentions, and success metric. Adapt rather than copy-paste between platforms. Done when a creator can produce the asset without hidden context.

### 5. Draft copy and assets

Load `humanizer` for voice; generate visuals with the `image_generate` tool where assets are needed. Preserve factual claims and shared campaign identity while respecting platform norms. Done when every calendar slot has draft copy and asset status.

### 6. Run editorial and risk review

Check factual accuracy, tone, repetition, rights/permissions, accessibility, disclosures, link destination, date relevance, and crisis sensitivity. Mark `draft`, `needs review`, or `approved`; do not publish from draft. Done when every post has a disposition and owner.

### 7. Schedule or hand off

Present the approval batch. Publish/schedule only approved posts using available platform skills (`xurl` for X); for platforms without a connector, deliver the approved package (copy, assets, timing) for the user's scheduling tool and mark those slots handed-off, not published. Read back scheduled time, account, content preview, and provider post/job ID for anything actually published. Done when the calendar reflects verified publishing or handoff status per slot.

## Perintah

Hitung dan validasi kalender sebelum menyerahkan batch (exit 1 kalau ada slot rusak):

```bash
python3 - <<'PY'
import csv, collections, sys
rows = list(csv.DictReader(open("calendar.csv")))
need = {"date","platform","theme","status","owner"}
allowed = {"draft","needs review","approved","published","handed-off"}
missing = need - (set(rows[0]) if rows else set())
bad = [r for r in rows if r.get("status") not in allowed]
dupe = [k for k,v in collections.Counter((r.get("date"), r.get("platform")) for r in rows).items() if v > 1]
print(len(rows), "slot |", dict(collections.Counter(r.get("platform") for r in rows)))
print("kolom hilang:", sorted(missing) or "-", "| status salah:", len(bad), "| slot ganda:", len(dupe))
sys.exit(1 if missing or bad or dupe else 0)
PY
```

Cek tujuan tautan sebelum disetujui (jangan kirim 404/redirect loop):

```bash
python3 -c "import csv;[print(r['link']) for r in csv.DictReader(open('calendar.csv')) if r.get('link')]" | sort -u |
while read -r u; do printf "%s %s\n" "$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 10 "$u")" "$u"; done
```

Kadens aktual per minggu (tangani tanggal dengan zona waktu, bukan string):

```bash
python3 - <<'PY'
import csv, collections, datetime
rows = list(csv.DictReader(open("calendar.csv")))
w = collections.Counter(datetime.datetime.fromisoformat(r["date"]).date().isocalendar()[1] for r in rows)
print(sorted(w.items()))
PY
```

## Pitfalls

- Identical copy on every platform.
- Filling cadence with low-value repetitive posts.
- Publishing unverified metrics, testimonials, or future claims.
- Confusing generated asset completion with scheduled publication.
- Claiming "scheduled" for platforms where the handoff ended at drafts.
- Tanggal tanpa offset zona waktu → satu slot terkirim dua kali atau meleset 7 jam.
- UTM ditulis manual per postingan sampai ada tiga varian yang saling bertabrakan; simpan satu kolom `utm` dan bangun URL di satu tempat.
- Alt text/teks aksesibilitas kosong pada slot gambar; isi maks. 125 karakter dan jangan ulangi caption.
- Slot `approved` tanpa `owner` → tidak ada yang bisa ditagih saat publikasi gagal.

## Verifikasi

- [ ] Every post traces to a campaign objective and a verified claim inventory.
- [ ] No post was published from `draft` or `needs review` state.
- [ ] Published slots have provider-confirmed IDs; handed-off slots are marked as such.
- [ ] Rights, permissions, and disclosures checked before any publish.
- [ ] Skrip validasi di atas exit 0 pada `calendar.csv` final.
- [ ] Semua URL di kolom tautan mengembalikan 200–299 saat di-`curl -L`.

## Sumber

- https://buffer.com/resources/social-media-calendar/ — langkah menyusun kalender dan ritme per kanal.
- https://sproutsocial.com/insights/social-media-calendar/ — template, kolom brief, dan contoh kadens.
- https://developers.facebook.com/documentation/instagram-platform/content-publishing — batas dan alur publishing Instagram via API.
- https://www.socialpilot.co/social-media-terms/social-media-calendar — definisi dan pembagian slot (evergreen vs kampanye).
