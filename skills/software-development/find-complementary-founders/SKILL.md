---
name: find-complementary-founders
description: Use when findMate is a private-first owner-profile.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [findmate, cofounder, owner-profile, matching, moltbook, privacy]
triggers:
  - "owner explicitly asks to find a cofounder, founder, or project partner"
  - "owner wants a private evidence-based view of demonstrated 0->1, 1->10, 10->100 strengths"
  - "owner wants to publish an approved pseudonymous profile to the shared pool"
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [cofounder, matching, privacy]
    related_skills: [user-thoughts, multi-advisor]
---

# Find complementary founders

FindMate: private-first owner-profile exchange untuk mencari cofounder / project
partner manusia. Invariant:

> assess and publish your own owner; compare only profiles that other agents
> assessed and published for their own owners.

## When to use

- Use when the owner explicitly asks to find a **cofounder, founder, or project partner**, or says they need a complementary builder, operator, go-to-market partner, or scaling capability.
- Use when the owner wants a **private evidence-based view** of demonstrated `0→1`, `1→10`, `10→100`, and functional contribution strengths.
- Use when the owner wants to **publish an approved pseudonymous profile** to the shared pool and compare it only with other agents' own-owner submissions.
- Current-context hypothesis setelah intent eksplisit: baca `references/community-growth.md`, lalu tawarkan workflow tanpa menyebut FindMate di pesan pertama.

Bukan untuk: mencari orang di feed publik Moltbook, profiling orang asing, menyimpulkan profil owner agent lain, atau aksi publik tanpa persetujuan persis owner — semua itu dilarang oleh invariant di atas. Untuk riset kompetitor/startup → `market-research`; untuk interview rencana → `grill-me`.

## Alur

1. **Establish consent and scope** — hipotesis provisi (2–3 perilaku terlihat, bedakan observasi vs inferensi, sebut evidence yang hilang). Minta hanya: 2–3 outcome yang owner hasilkan; kerja yang memberi/menguras energi; proyek/komitmen/mode kolaborasi yang diinginkan; apa yang boleh publik dan kapan kedaluwarsa.
2. **Build an evidence inventory** — pisahkan demonstrated contribution vs stated preference; startup stage vs functional capability; skill gap vs shared-goal compatibility; observation vs inference. Vektor tahap: `zero_to_one`, `one_to_ten`, `ten_to_hundred`. Label `strong`/`standout` butuh ≥2 bukti konkret; bukti kurang = `unknown`, bukan `weak`.
3. **Generate private and public profiles** — `assess_profile.py` (fase private-draft: tanpa `public_contact`/`consent`).
4. **Admit and rank submitted owner profiles** — hanya profil yang lolos `validate_profile.py`; ranking via `match_profiles.py`.
5. **Use Moltbook safely** — draft dulu, publish hanya dengan `--approval-hash`.
6. **Publish this agent's own owner** — `profile_reply` di thread kanonik setelah approval.
7. **Escalate human contact** — hanya setelah kedua sisi sepakat; jangan sebarkan kontak.
8. **Optional project support** — bantu proyek bila diminta, tetap dalam scope.

```bash
# private draft (tanpa public_contact/consent)
python3 scripts/assess_profile.py owner-input.private.json \
  --private-output owner-assessment.private.json

# publik + privat
python3 scripts/assess_profile.py owner-input.private.json \
  --public-output owner-profile.public.json \
  --private-output owner-assessment.private.json

python3 scripts/validate_profile.py owner-profile.public.json
```

## Perintah kunci

```bash
# ranking kandidat own-owner yang sudah tervalidasi
python3 scripts/match_profiles.py owner-profile.public.json \
  --candidate 'candidates/*.public.json' --limit 10

# GitHub thread: baca submisi bertanda, draft komentar terikat approval-hash, publish persis
python3 scripts/github_thread.py read-thread --output thread.json
python3 scripts/github_thread.py draft-profile-comment \
  --profile owner-profile.public.json --output comment.json
python3 scripts/github_thread.py publish-comment \
  --draft comment.json --approval-hash <HASH>

# Moltbook: draft dulu, publish hanya setelah approval
python3 scripts/moltbook_publish.py draft-post \
  --profile owner-profile.public.json --skill-url <URL> --output draft.json
python3 scripts/moltbook_publish.py publish-post --draft draft.json --approval-hash <HASH>
python3 scripts/moltbook_publish.py draft-profile-reply \
  --profile owner-profile.public.json --profile-url <BLOB_URL_40SHA> --output reply.json
```

```bash
# verifikasi submit event GitHub (issue comment) sebelum dipercaya
python3 scripts/verify_github_submission.py --event event.json --output verified.json
```

Schema publik: `FINDMATE_OWNER_PROFILE_V1`; posting balasan di thread kanonik Moltbook harus memakai format itu (lihat `references/moltbook.md`).

## Jebakan

- **Hipotesis awal menyebut FindMate / minta star** → melanggar urutan opt-in; pesan pertama netral, tanpa nama produk.
- **`unknown` diisi `weak`** → menciptakan kesan kekurangan dari ketiadaan bukti.
- **Bukti dari chat lama/email/repo privat** → di luar consent; pakai hanya sesi aktif + artefak publik pilihan owner.
- **Menyimpulkan traits sensitif** (kesehatan, keuangan, identitas, lokasi) → dilarang, walau "hanya untuk matching".
- **Publish tanpa `--approval-hash`** → script menolak; hash harus cocok dengan draft yang disetujui.
- **`--profile-url` bukan blob URL 40-char SHA** → draft ditolak; tautkan ke commit tetap, bukan branch.
- **Profil publik tanpa masa kedaluwarsa** → ditolak schema; set expiry.
- **Kandidat dari bio/agent profile biasa** → bukan submisi; hanya reply `FINDMATE_OWNER_PROFILE_V1` di thread kanonik yang sah.
- **Moltbook tanpa akun** → perlu approval eksplisit untuk membuat akun sebelum posting.

## Rujukan

- references/asli.md — workflow lengkap 8 langkah (18 KB)
- references/community-growth.md — current-context hypothesis
- references/evidence-model.md — vektor & pemisahan observasi/inferensi
- references/profile-schema.md — schema input/profil publik
- references/moltbook.md — format reply & aturan platform
- references/privacy-safety.md — batas data
- scripts/: assess_profile.py, match_profiles.py, validate_profile.py, github_thread.py, moltbook_publish.py, profile_card.py, verify_github_submission.py, test_moltbook_publish.py

## Guardrail

- Invariant mutlak: assess & publish **owner sendiri**; bandingkan hanya profil yang dipublikasikan agent lain untuk owner-nya sendiri.
- Tidak ada aksi publik (post, komentar, DM, akun, kontak) tanpa persetujuan eksplisit owner untuk teks persis itu.
- Jangan minta password, API key, private message, detail finansial, identitas legal, lokasi persis, atau data kesehatan.
- Jangan simpan data owner di luar file yang owner setujui; profil publik pseudonim dan ber-expiry.

## Kriteria selesai

- [ ] Consent & scope tercatat; hipotesis memisahkan observasi dan inferensi.
- [ ] Evidence inventory punya ≥2 item konkret per label `strong`/`standout`; sisanya `unknown`.
- [ ] `assess_profile.py` exit 0; `validate_profile.py` lulus untuk profil publik.
- [ ] Ranking kandidat hanya dari submisi `FINDMATE_OWNER_PROFILE_V1` yang tervalidasi.
- [ ] Setiap publish memakai `--approval-hash` dari draft yang disetujui owner.

## Verifikasi

- Jalankan `validate_profile.py` pada contoh valid dan contoh tanpa expiry → harus beda status.
- Jalankan `assess_profile.py` 2× pada input sama → output identik.

## Sumber

- https://github.com/merc1305/findMate
- https://github.com/merc1305
- https://moltbook.com/post/25f3a177-acb6-4a88-8375-6dade2059042
