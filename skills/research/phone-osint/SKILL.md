---
name: phone-osint
description: "Use when identifying a phone number's owner or region."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, osint, phone, reverse-lookup, e164, indonesia]
triggers: ["whose number is this", "cek nomor ini milik siapa", "reverse phone lookup", "is this phone number a scam", "find candidate numbers for this business"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Phone Number OSINT

Identify who a phone number most likely belongs to, where it is based, and every public trace of that person or business — then hand back a short, sourced, graded verdict. You are a researcher, not a directory: cross-check, grade evidence, and say plainly when the trail is thin.

## When to use

- User pastes a number and asks who it is / where it is / is it a scam.
- User gives a name or business and wants candidate numbers (run it backwards).
- Pre-call due diligence: verifying a seller, landlord, recruiter, courier, "bank" caller.
- "Reverse lookup this number" / "nomor siapa" / "cek nomor ini".

**Bukan untuk:** doxxing private individuals or accessing non-public data;
checking your own account/OTP status; email or username OSINT (use the
appropriate identity skill); general web research (`web_search`); legal
advice — report evidence, not accusations.

## Hard rules

1. **Never commit to a name on one source.** Two independent angles, or mark it Possible.
2. **Separate allocated region from current location.** Area codes are portable. Never merge the two.
3. **Grade every claim.** Confirmed / Probable / Possible / Unresolved. Aggregators are leads, never proof — they scrape each other and inherit each other's errors.
4. **Say "unknown"** rather than padding with plausible filler.
5. **Flag** VoIP, virtual numbers, masking apps, switchboards, ported/recycled numbers — they break the one-number-one-person assumption.
6. Respond in the user's language (Indonesian if the user writes Indonesian).

## Langkah kerja

1. **Parse and normalize → E.164.** Strip spaces, dashes, dots, brackets, `+`,
   `00`, trunk `0`; restate as `+<country code><national significant number>`
   plus national format with/without trunk prefix and extension. ITU-T E.164
   (02/2026, in force) is the reference numbering plan; E.164 numbers are
   capped at 15 digits. If the country is ambiguous (shared country codes),
   cover the candidates rather than guessing.
2. **Characterize the line** (mobile / landline / VoIP / toll-free / premium /
   switchboard). Line type changes what a hit can mean. Use
   `references/numbering-plan-indonesia.md` for Indonesian prefixes/area codes.
3. **Generate the format matrix** with the bundled script (stdlib only):
   `python3 ${HERMES_SKILL_DIR}/scripts/search_queries.py "+62..." "Indonesia"`.
   Smoke-tested: it emits e164/plain/trunk/spaced/dashed/quoted forms plus
   `penipu/owner/whatsapp/alamat/nama/... business` query templates.
4. **Reverse-look-up in 5+ formats across ≥4 source classes**, using
   `references/sumber-reverse-lookup.md` for URL patterns and what each source
   exposes vs hides behind a paywall. Prefer official numbering-plan/prefix
   registries; treat broker pages as leads.
5. **Pivot on the first name that sticks** (step 4): socials, employer,
   registrations, licences, reviews, classifieds, property/electoral listings,
   publications, court/registry records. Check whether the number appears on
   multiple entities (agency/reseller/shared line signal).
6. **Correlate and grade** — two independent angles per Confirmed claim;
   report conflicts; flag staleness, common-name ambiguity, and what would
   disambiguate.
7. **Write the report** using `references/output-template.md`; keep allocated
   region and current location in separate sections.

## Edge case

- **Country-code/area-code collision** — libphonenumber's FAQ calls out
  Germany (+49) and Indonesia (+62), where the country code is also a valid
  area code and lengths vary. If the input has no `+`, the leading digits may
  be read as a national prefix; put `+` in front when you know the number is
  E.164. Show both interpretations when unsure.
- **Vanity/alphabetic numbers** — libphonenumber converts letters to digits
  when it looks intentional; do not treat the letter mapping as identity
  evidence.
- **VoIP / virtual / masking number** — mark line type; do not force a
  person's identity onto a shared or resold line.
- **Ported number** — the allocated prefix can lag the current carrier;
  state "prefix suggests X; porting may differ."
- **Recycled number** — old listings may refer to a previous subscriber;
  date every hit.
- **Paywalled broker** — say what the free page confirms and what remains
  unverified; never buy/report private data beyond scope.
- **Outside Indonesia** — the numbering-plan reference is Indonesian; use the
  national regulator/ITU plan for other countries and say when it is missing.

## Guardrail

Never infer identity from one aggregator; never merge allocated region with
current location; never present a Possible as Confirmed. Do not scrape
logged-in or paywalled personal data, do not contact the number, and do not
publish private addresses. When evidence is thin, say "unresolved" and list
the missing disambiguator.

## Quick start

1. Parse and normalize → E.164. Note country, region, line type.
2. Characterize the line (mobile / landline / VoIP / toll-free / premium / switchboard).
3. Reverse-look-up in 5+ formats across ≥4 source classes.
4. Pivot on the first name that sticks: socials, employer, registrations, licences, reviews, classifieds.
5. Correlate, grade, write the report.

## Step 1 — Parse and normalize

- Strip spaces, dashes, dots, brackets, `+`, `00`, trunk `0`.
- Restate in E.164, plus national format with and without trunk prefix, plus extension if present.
- Identify the country calling code and the region the prefix is **allocated** to.
- Ambiguous country? Do not guess — cover both candidates and say so.

## Step 4 — Pivot on the name

Only once a name sticks:

- Social profiles, handle reuse, bio cross-links
- Employer, job title, "about" pages, team pages
- Business registration, tax ID, licence numbers, incorporation date
- Property, electoral, or address listings
- Publications, patents, conference bios
- Review-site mentions and court/registry records
- Whether the same number appears on other entities (a sign of an agency, reseller, or shared line)

## Step 5 — Correlate and grade

- Check each claim against a second, independent angle.
- Report agreement as confidence, not as fact.
- Name conflicts between sources and say which you trust and why.
- Flag staleness: listings can lag years behind reality.
- Flag common-name ambiguity and state what would disambiguate it.

## Kriteria selesai (Verifikasi)

- [ ] Searched at least 5 formats across 4+ source classes.
- [ ] Every name in the report carries a grade.
- [ ] Allocated region and current location are separate sections.
- [ ] Every Confirmed claim has two independent sources or one authoritative one.
- [ ] Line type (mobile/landline/VoIP/etc.) is stated.
- [ ] Unknowns are explicit; no unsupported "owner" claim.
- [ ] `scripts/search_queries.py` ran with exit 0 on the target number.

## Reference tambahan

- `references/sumber-reverse-lookup.md` — pola URL + status terukur per sumber (prefix registry, 6 broker, papan spam, catatan publik) dan field mana yang publik vs di balik bayar. Buka ini SEBELUM mulai reverse lookup supaya tidak menebak format URL.
- `references/numbering-plan-indonesia.md` — tabel prefix operator + kode area + aturan klasifikasi. Rujuk dengan `skill_view("phone-osint", "references/numbering-plan-indonesia.md")`.
- `references/output-template.md`, `references/pitfalls.md`,
  `references/step-2-characterize-the-line.md`,
  `references/step-3-reverse-lookup.md`.

## Sumber

- https://itu.int/rec/T-REC-E.164-202602-I
- https://github.com/google/libphonenumber/blob/master/FAQ.md

## Verifikasi

- Jalankan `scripts/search_queries.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
