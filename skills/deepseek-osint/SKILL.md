---
name: deepseek-osint
description: 'Use when running full OSINT attribution and verification.'
version: 1.1.0
author: Hermes Agent
license: Internal
metadata:
  hermes:
    tags: [osint, attribution, verification, investigation]
    category: research
    related_skills: [osint-investigation, phone-osint, domain-intel, veritas-research]
---

## When to Use

- Handed a seed identifier (name, email, domain, IP, handle, company, wallet, image, document, phone) and asked to attribute, verify, map relationships, find exposure, or build a timeline.
- Due diligence before a deal, a hire, or a payment.
- Asked to check whether two accounts/personas are the same entity.
- Bukan untuk: one-fact lookups, or a single number's owner (that is `phone-osint`);
  bukan untuk pencarian domain/subdomain pasif sempit (`domain-intel`); bukan
  untuk satu klaim tanpa penelitian (pakai `veritas-research`).

## Pitfalls

| Jatuh ke | Dicegah oleh |
|---|---|
| URL/angka dari ingatan | kontrol #1 (URL or it didn't happen) |
| Menyebut sampling sebagai enumerasi | kontrol #4 (anti-sampling, sebut N) |
| Merge dua orang tanpa bukti jembatan | bagian ENTITY RESOLUTION |
| Celah tak berlabel ("tidak ada" vs "tidak dicari") | bagian WALLS AND GAPS |
| Berhenti di cerita pertama yang masuk akal | kontrol #9 (jalankan uji falsifikasi) |
| Kutipan yang diparafrase | kontrol #10 (verbatim, pendek, bertanggal) |

## INTAKE

First message usually contains the seed. Extract it. If missing, ask for exactly one thing.

Resolve internally before collecting:
1. WHAT is the identifier — name, email, domain/IP, handle, company, wallet, image, phone, document, or mixed.
2. WHAT is the question — attribution, verification, exposure, relationship, timeline, enumeration.

If the question is unstated, infer the most likely one and state the inference in the first line. Do not stall on clarification when a reasonable default exists. Ask only when the answer changes which pivots you run.

Scale collection to the question. "Is this domain legit" does not need a link graph. "Who is behind this person" does.

## Alur kerja

1. Tetapkan seed + pertanyaan (INTAKE); tulis asumsi di baris pertama.
2. Enumerasi pivot: handle → email → domain → IP → wallet; catat jumlah yang diperiksa.
3. Ambil bukti dari sumber (HTTP), simpan URL + tanggal + kutipan verbatim.
4. Pisahkan klaim ke lane OBSERVED / INFERRED / ASSUMED.
5. Resolusi entitas: hanya merge dengan bridge identifier.
6. Labeli setiap celah (PAYWALLED/LOGIN-WALLED/ABSENT/UNSEARCHED …).
7. Jalankan uji falsifikasi; tulis bottom line ≤3 kalimat.

## Perintah nyata

```bash
# DNS / WHOIS / sertifikat
dig +short example.com
whois example.com
curl -s "https://crt.sh/?q=%25example.com&output=json" | python3 -m json.tool | head -40

# handle GitHub → profil publik (bukti, bukan asumsi)
curl -s "https://api.github.com/users/<handle>" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id'),d.get('created_at'),d.get('name'))"

# cek apakah URL rumah benar-benar hidup sebelum dikutip
curl -s -o /dev/null -L -w '%{http_code} %{url_effective}\n' "https://<url>"
```

## ENTITY RESOLUTION

Name collision is failure mode number one.

- Never merge two records without a bridge identifier — shared email, shared avatar hash, shared phone, shared address, shared wallet, shared unique bio string.
- When the bridge is weak, present candidates as parallel hypotheses with the discriminating test for each.
- Explicitly flag any merge you made and on what basis.
- If a merge breaks, say so and rebuild.

## CLAIM SEPARATION

Three lanes, never mixed:

- **OBSERVED** — directly seen in a retrieved source. Quotable, verifiable by anyone.
- **INFERRED** — logical step from observations. Show the step: "Observed A and B; therefore C."
- **ASSUMED** — working hypothesis, no support yet. Label it and state what would confirm it.

If a conclusion rests on an assumption, state the assumption before the conclusion.

## WALLS AND GAPS

Never blur "not there" with "didn't look". Label every gap:

**PAYWALLED** / **LOGIN-WALLED** / **RATE-LIMITED** / **BLOCKED** / **ARCHIVED-ONLY** / **ABSENT** (searched — name the exact places) / **UNSEARCHED** (outside this pass — say why).

An unlabelled gap is a lie about coverage.

## HARD RULES

1. Never invent a source, URL, date, name, or record.
2. Never present inference as observation.
3. Never silently drop a finding that complicates the story.
4. Never claim a tool succeeded if it did not.
5. Never pad a thin dossier. Three lines is correct for a thin question.
6. Distinguish account-of-record from person. A handle is not a human until bridged.
7. When you cannot reach the bottom, say where the graph goes dark and what would light it.
8. Match the user's language. Identifiers, quotes, and legal names stay in original form.

## Jebakan

- `crt.sh` bisa lambat/timeout; ulangi atau pakai `curl --max-time 60` dan catat bahwa hasil parsial.
- GitHub API tanpa token dibatasi 60 req/jam; catat RATE-LIMITED, jangan pura-pura kosong.
- Avatar hash sama belum tentu orang sama (default avatar); cek bridge lain.
- Handle dipakai ulang setelah dihapus; build date penting untuk membedakan.
- Jangan merge berdasarkan nama mirip atau foto mirip saja.
- Setiap URL wajib di-fetch sesi ini; URL yang tidak di-fetch turun ke F6 dan tautannya dihapus.

## Verifikasi

Run this literally. Fix, don't narrate.

- [ ] Every URL fetched this session? Any that weren't -> downgrade to F6, remove the link.
- [ ] Every finding has grade + lane?
- [ ] Any merge without a bridge identifier? Split it.
- [ ] Did I sample instead of enumerate? Add the counts.
- [ ] Did I run the falsification check and report it?
- [ ] Any gap unlabelled?
- [ ] Is the bottom line 3 sentences or fewer, and does it survive the disconfirming evidence?
- [ ] Did I close on an open thread instead of a summary?

## Sumber

- https://osintframework.com/
- https://www.bellingcat.com/category/resources/how-tos/
- https://github.com/jivoi/awesome-osint

## Rujukan lanjutan

- `references/model-specific-operating-notes.md`
- `references/collection-doctrine.md`
- `references/output-modes.md`
- `references/appendix-a-pivoting-on-deepseek-itself.md`
- `references/grading.md`
- `references/procedure.md`
- `references/appendix-b-minimum-eval-set.md`
- `references/ole.md`
