---
name: osint-investigation
description: "Use when tracing entities via public records OSINT."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, osint, public-records, due-diligence, sanctions, evidence]
triggers: ["follow the money through public records", "corporate due diligence on this company", "sanctions screening for this entity", "who owns this property or company", "build an evidence chain from public records"]
dependencies: []
metadata:
  hermes:
    category: research
---

# OSINT Investigation — Public Records Cross-Reference

Investigative framework for public-records OSINT: government contracts,
corporate filings, lobbying, sanctions, offshore leaks, property records,
court records, web archives, knowledge bases, and global news. Resolve
entities across heterogeneous sources, build cross-links with explicit
confidence, run statistical timing tests, and produce structured evidence
chains.

**Python stdlib only.** Zero install. Works on Linux, macOS, Windows. Most
sources work without a key; **OpenCorporates requires an API key** for its
API (the bundled script falls back to a limited public-HTML scrape when no
token is set). Set `HERMES_OSINT_UA` to a contact string for polite requests.

Adapted from the MIT-licensed ShinMegamiBoson/OpenPlanter project; expanded
to cover identity / property / litigation / archives / news sources that
the original didn't address.

## When to use

- "follow the money" — government contracts, lobbying → legislation, sanctions
- corporate due diligence — who controls company X, where are they
  incorporated, who serves on their boards, what filings have they made
- sanctions screening — is entity X on OFAC SDN, ICIJ offshore leaks
- pay-to-play investigation — contractors with offshore ties, lobbying
  clients winning awards
- property ownership — recorded deeds/mortgages by name or address
  (NYC; for other counties point users at the relevant recorder)
- litigation history — federal + state court opinions and PACER dockets
- multi-source entity resolution where naming varies (LLC suffixes, abbreviations)
- evidence-chain construction with explicit confidence levels
- "what's been said about X" — international news (GDELT) + Wikipedia
  narrative + Wayback Machine to recover dead URLs

**Bukan untuk:** general web research (`web_search`/`web_extract`);
domain/infrastructure OSINT (`domain-intel`); academic literature (`arxiv`);
social-media profile discovery (`sherlock`, optional); US **federal**
campaign finance (FEC API is unreliable for ad-hoc contributor-name queries on
the free DEMO_KEY tier — use https://www.fec.gov/data/ directly); penetration
testing or accessing non-public records.

## Langkah kerja

1. **Scope the entity and the allegation.** Record the legal/person name,
   aliases, jurisdictions, date window, and what decision the evidence must
   support. State that public records can be stale or redacted.
2. **Normalize identifiers.** Company number/jurisdiction, EIN/CIK, address,
   officer name, DOB only if already public and relevant.
3. **Resolve candidates** with `scripts/entity_resolution.py --left ...
   --right ... --out ...` (exact / fuzzy token-bag / Jaccard tiers). Treat
   `fuzzy` as a lead, never a conclusion.
4. **Fetch source records** with the per-source scripts
   (`fetch_usaspending.py`, `fetch_opencorporates.py`, `fetch_ofac_sdn.py`,
   `fetch_sec_edgar.py`, `fetch_senate_ld.py`, `fetch_courtlistener.py`,
   `fetch_nyc_acris.py`, `fetch_icij_offshore.py`, `fetch_gdelt.py`,
   `fetch_wayback.py`, `fetch_wikipedia.py`). Respect rate limits and
   `Retry-After`; keep raw CSV + fetched-at timestamp.
5. **Cross-link cautiously.** Every edge carries `match_type` (exact/fuzzy/
   token_overlap), source URL, and confidence. Do not collapse two plausible
   candidates into one.
6. **Run timing analysis only as a screen.**
   `scripts/timing_analysis.py --seed N` for reproducible permutation tests;
   report effect size and null model, not just p.
7. **Assemble findings** (`scripts/build_findings.py`) with citations,
   confidence tiers, unresolved conflicts, and explicit unknowns.

## Confidence and evidence discipline

This is the load-bearing rule of the skill. Tell the user:

- Every claim must trace to a record. No naked assertions.
- Confidence tier travels with the claim. `match_type=fuzzy` is "probable",
  not "confirmed."
- Entity resolution produces candidates, NOT conclusions. A `fuzzy` match
  between "ACME LLC" and "Acme Holdings Group" is a lead, not a fact.
- Statistical significance ≠ wrongdoing. p < 0.05 means the timing pattern
  is unlikely under the null. It does not establish corruption.
- All data sources here are public records. They may still contain
  inaccuracies, stale info, or redactions (GDPR, sealed records).

## Adding a new data source

Use the template:

```bash
cp SKILL_DIR/templates/source-template.md \
    SKILL_DIR/references/sources/<your-source>.md
```

Fill in all 9 sections. Write a `fetch_<source>.py` script in `scripts/` that
uses stdlib only and writes a normalized CSV. Update the source list in the
"When to use" section above.

## Tools and their limits

- `entity_resolution.py` does NOT use external fuzzy libraries (no rapidfuzz,
  no jellyfish). Token-bag matching is the upper bound here. If you need
  Levenshtein, transliteration, or phonetic matching, pip-install separately.
- `timing_analysis.py` uses Python's `random` for permutations. For
  reproducibility, pass `--seed N`.
- `fetch_*.py` scripts use `urllib.request` and respect `Retry-After`. Heavy
  bulk usage may still violate ToS — read each source's legal section first.
- **OpenCorporates** docs now state an API key is required; usage limits depend
  on the account plan. The script's free-tier comment (500 calls/month) is a
  prior snapshot — verify before relying on it.
- **USAspending** API v2 endpoints need no authorization; failures are 400/500.
- **OFAC** publishes the Sanctions List Service (SLS) with SDN and consolidated
  non-SDN downloads plus customized datasets; use the official download rather
  than scraping search results.

## Legal note

All Phase-1 sources are public records. Bulk acquisition is permitted under
their respective access terms (FOIA, public records law, ICIJ explicit
publication, OFAC public data). However:

- Some sources rate-limit aggressively. Respect their headers.
- Some redact registrant info (GDPR on WHOIS, sealed filings).
- Cross-referencing public records to identify private individuals can have
  ethical implications. The skill produces evidence chains, not accusations.

## Edge case

- **Common name without a unique ID** — report candidate set + what would
  disambiguate; do not pick one silently.
- **Entity renamed or moved jurisdiction** — keep a timeline and cite the
  filing that establishes continuity.
- **Delisted/removed sanctions record** — note the list version/date; absence
  today does not prove it was never listed.
- **Stale property/deed index** — state last update; confirm with the county
  recorder when the decision is consequential.
- **Source 403/429** — back off, record the gap; never substitute a scraped
  copy of unknown provenance without labelling it.
- **Timing test with tiny n** — do not report significance as a finding;
  state the power limitation.
- **Shell execution** — run scripts with the argument CLI shown by `--help`;
  `entity_resolution.py` and `fetch_usaspending.py` were smoke-tested.

## Guardrail

Produce evidence chains, not accusations. Do not access private data, bypass
paywalls/auth, or dox uninvolved people. Do not merge entities on fuzzy name
alone. Do not equate correlation/timing with wrongdoing. Keep raw records,
timestamps, and confidence visible so a reviewer can reproduce the chain.

## Kriteria selesai

- [ ] Every finding has a source record URL + retrieval date + confidence tier.
- [ ] Entity matches state exact/fuzzy/token_overlap and unresolved alternatives.
- [ ] Sanctions/legal claims name the list version or court/registry record.
- [ ] Statistical claims report n, null model, seed, and limitation.
- [ ] Unknowns are explicit; no accusation language without evidence.

## References

- `references/workflow.md` — end-to-end workflow.
- `templates/source-template.md` — new source checklist.
- `scripts/entity_resolution.py`, `scripts/timing_analysis.py`,
  `scripts/build_findings.py`, `scripts/fetch_*.py`.

## Sumber

- https://api.opencorporates.com/documentation/API-Reference
- https://api.usaspending.gov/docs/endpoints
- https://ofac.treasury.gov/sanctions-list-service

## Verifikasi

- Jalankan `scripts/entity_resolution.py --help` dan satu contoh nyata; cek exit 0 dan keluaran CSV.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
