---
name: investor-outreach
description: 'Use when drafting investor cold emails or follow-ups.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [investor, fundraising, cold-email, intro, follow-up, copywriting]
triggers:
  - "tulis cold email ke investor atau VC"
  - "minta warm intro lewat koneksi bersama"
  - "follow-up setelah meeting atau tanpa balasan"
  - "update investor selama proses fundraising"
dependencies:
  - konteks spesifik tentang investor (portofolio, tesis, tulisan, koneksi)
  - bukti nyata (metrik, milestone, pelanggan) untuk dikutip
  - brand-voice (opsional) bila suara penulis penting
metadata:
  hermes:
    category: agent
---

# investor-outreach

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/investor-outreach/SKILL.md` (sumber asli).

# Investor Outreach

Write investor communication that is short, concrete, and easy to act on.

## When to Use

- Menulis cold email ke investor atau partner VC.
- Menyusun permintaan warm intro lewat koneksi bersama.
- Follow-up setelah meeting atau ketika belum ada balasan.
- Update investor selama proses fundraising.
- Menyesuaikan outreach dengan tesis fund atau kecocokan partner.

- Bukan untuk: pitch deck/teaser lengkap (`investor-materials`), negosiasi term sheet, atau email massal tanpa personalisasi — pesan tanpa konteks spesifik investor tidak boleh dikirim.

## Core Rules

1. Personalize every outbound message.
2. Keep the ask low-friction.
3. Use proof instead of adjectives.
4. Stay concise.
5. Never send copy that could go to any investor.

## Voice Handling

If the user's voice matters, run `brand-voice` first and reuse its `VOICE PROFILE`.
This skill should keep the investor-specific structure and ask discipline, not recreate its own parallel voice system.

## Hard Bans

Delete and rewrite any of these:
- "I'd love to connect"
- "excited to share"
- generic thesis praise without a real tie-in
- vague founder adjectives
- begging language
- soft closing questions when a direct ask is clearer

## Cold Email Structure

1. subject line: short and specific
2. opener: why this investor specifically
3. pitch: what the company does, why now, and what proof matters
4. ask: one concrete next step
5. sign-off: name, role, and one credibility anchor if needed

Contoh kerangka (ganti semua placeholder dengan fakta):

```
Subject: Invoice reconciliation for 12k e-commerce stores

Hi <Name> — you backed <PortfolioCo> and wrote about <specific thesis>.
We cut month-end close for e-commerce finance teams from 5 days to 4 hours.
12 paying stores, $9.4k MRR, 8% weekly growth since March.

Open to a 20-minute call next Tuesday or Wednesday?
<Name>, CEO <Company> — ex-<Company>, built <credible thing>
```

## Personalization Sources

Reference one or more of:
- relevant portfolio companies
- a public thesis, talk, post, or article
- a mutual connection
- a clear market or product fit with the investor's focus

If that context is missing, state that the draft still needs personalization instead of pretending it is finished.

## Follow-Up Cadence

Default:
- day 0: initial outbound
- day 4 or 5: short follow-up with one new data point
- day 10 to 12: final follow-up with a clean close

Do not keep nudging after that unless the user wants a longer sequence.

Follow-up membawa **data baru** (traction, pelanggan, produk), bukan "just bumping this";
final follow-up menyatakan penutup yang jelas dan membuka pintu untuk meringkas.

## Warm Intro Requests

Make life easy for the connector:
- explain why the intro is a fit
- include a forwardable blurb
- keep the forwardable blurb under 100 words

Tambahan: tulis blurb sebagai teks yang bisa diteruskan apa adanya (tanpa "please intro me"),
sebut satu alasan konkret cocok dengan investor, dan tawarkan satu langkah berikutnya.

## Post-Meeting Updates

Include:
- the specific thing discussed
- the answer or update promised
- one new proof point if available
- the next step

## Quality Gate

Before delivering:
- the message is genuinely personalized
- the ask is explicit
- the proof point is concrete
- filler praise and softener language are gone
- word count stays tight

## Perintah nyata

```bash
# draft disimpan dulu, lalu cek panjang dan frasa terlarang
cat > /tmp/cold-email.md <<'EOF'
Subject: ...
EOF
wc -w /tmp/cold-email.md
grep -inE "i'd love to connect|excited to share|reach out|circling back|quick question|touch base|synergy" /tmp/cold-email.md
grep -inE "20-minute|call|meeting" /tmp/cold-email.md   # pastikan ada satu ask konkret
```

## Jebakan

- **Personalisasi palsu.** "I've been following your work" bukan personalisasi; sebut portofolio,
  tulisan, atau tesis spesifik yang bisa diverifikasi.
- **Dua atau lebih ask.** Satu email = satu langkah berikutnya (call 20 menit, kirim deck, intro).
- **Bukti tidak bisa dicek.** Metrik harus punya dasar; jangan membulatkan atau mengarang traction.
- **Terlalu panjang.** Cold email idealnya <150 kata; blurb intro <100 kata. Paragraf pembuka
  boleh dihapus tanpa merusak pesan → hapus.
- **Terlambat follow-up.** Jeda >7 hari setelah email pertama menurunkan peluang; pakai kalender
  day 4–5 dan day 10–12, bukan "nanti".
- **Menyebut partner yang salah.** Cek siapa yang mengurus stage/industri itu di fund tersebut;
  mengirim ke partner yang tidak relevan = no.
- **Melampirkan deck di email pertama.** Tautan atau ringkasan 3 baris lebih mudah dibaca;
  deck dikirim setelah minat.
- **Mengklaim NDA atau exclusivity di awal.** Permintaan itu memperlambat; fokus ke kecocokan.

## Verifikasi

- Draft lolos `grep` frasa terlarang (tanpa hasil) dan `wc -w` sesuai batas (<150 kata email, <100 kata blurb).
- Setiap draf menyebut minimal satu alasan spesifik yang hanya berlaku untuk investor itu.
- Ada satu ask dengan langkah dan waktu yang jelas.
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan

- Sumber: `affaan-m/ECC` — `.agents/skills/investor-outreach/SKILL.md`

## Sumber

- https://github.com/affaan-m/ECC — repo asal skill investor-outreach (MIT-nya dicek di repo).
- https://www.ycombinator.com/library/4D-how-to-write-a-cold-email — panduan cold email YC.
- https://www.sequoiacap.com/article/writing-a-business-plan/ — cara menyusun narasi bisnis untuk investor.
