# HackenProof platform mechanics

## Reputation gates (check this before auditing a target)

Every program page declares a `N points required` gate on the Submit Report button. Observed values: 50, 100, 120, 150, plus a set of programs with **no gate at all**. Read it in one line:

```bash
curl -s -A "Mozilla/5.0" "https://hackenproof.com/programs/<slug>" | grep -oE '[0-9]+ points required' | head -1
```

If the gate is above your score, no amount of report quality unlocks the button — either raise reputation first or file elsewhere. Wasting an audit on an unreachable program is the single most expensive planning mistake on this platform.

## How reputation is earned

| Event | Points |
|---|---|
| Profile completion (avatar 30 + country 10 + bio 20 + social 20) | +80 total |
| Low resolved | +10 |
| Medium resolved | +30 |
| High resolved | +50 |
| Critical resolved | +100 |
| Duplicate | +5 |
| Informative | +2 |
| Not Applicable | −5 |
| Spam | −20 |
| Out of scope | 0 |

Consequences that should drive planning:

- A fresh account sits at **80 after filling the profile** — one accepted Medium crosses a 100 gate, one accepted High crosses 120.
- A rejected/N-A Low costs 5 points and delays every later crossing. Never submit a Low just to "have something in flight"; it is a net negative.
- Duplicates still pay +5, so a high-confidence duplicate on a gated program is not worthless — but a fee-paying duplicate is.

## Fees

Programs **without** a reputation gate charge a submission fee (order of ~$5) deducted from the account balance, and it is **not refunded** when the report is later ruled duplicate or N/A. Strategy: once a gate is cleared, submit the good findings there for free; treat fee-only programs as reserved for genuinely novel findings with low duplicate risk.

## Mandatory report rules

- Submission lewat dashboard; selain form UI, SPA-nya memakai REST internal `dashboard.hackenproof.com/api/internal/...` yang bisa dipanggil dengan `Authorization: Bearer <token hunter>` (draft → PATCH field → lampiran → publish). Resep lengkap + jebakan reCAPTCHA: `references/hackenproof-dashboard-api-submit.md`. Tidak ada kanal email.
- The account email must match the address you use for any program correspondence.
- Most programs require submission **within 24 hours of discovery**.
- A **runnable PoC is mandatory**; AI-written reports without a working PoC are rejected. Attach the PoC project (Foundry harness, script, evidence log) rather than describing it.

## MCP endpoint (read/triage only)

`https://mcp.hackenproof.com` with header `X-Api-Key: <hunter profile key>` exposes ~28 tools: read program policy and the in-scope asset table verbatim, list report history (useful for dedup), and set severity/labels/comments on existing reports. **There is no MCP submit tool**; filing goes through the dashboard — either the web form or its internal REST API (`references/hackenproof-dashboard-api-submit.md`).

Practical use: dump policy/scope/rewards into `recon/hp_program_info.json` at the start of every hunt, so scope wording and reward bands are quoted from the platform rather than paraphrased.

## Program pool API (public, no key)

```
https://hackenproof.com/programs-api/programs?by_program_type=bug_bounty&by_status=live
```

Response shape: `{programs, total_items, next_page, prev_page, filter_attributes}` — and `programs` holds **only one page (≈20 rows)**. Reading page 1 alone reports "no candidates left" and stops a sweep early; follow `next_page` (or add the page param) until `total_items` is covered.

Per-program fields that drive planning: `min_reputation_points` (the gate, same number shown as "N points required"), `submission_cost` (fee in USD, `0` = free), `max_bounty`, `submitted_reports`, `start_date`, `kyc_required`, `poc_required`, `slug`, `title`.

Filter the full list against your own score:
- **gate ≤ your reputation AND cost = 0** → the free pool; work these first (a duplicate costs nothing).
- **gate ≤ your reputation AND cost > 0** → reachable, but spend a fee only on a novel, low-duplicate finding.
- **gate > your reputation** → unreachable, however good the report is; no amount of quality unlocks the button.

Plan for the pool being **finite**: every free programme under a given gate gets consumed and the tail is single-digit. When it is dry, growth comes from (a) polling this API on a schedule so a freshly published programme with gate ≤ your score and cost 0 is claimed before a competitor takes it, or (b) platforms with neither gate nor fee. Re-verify gates against the live API rather than a stale note — gates move and programmes retire.

## Triage reality

HackenProof's own team triages first; expect 1–4 weeks before a verdict. Track submissions in a single status file (target, severity, submitted date, verdict, follow-up date) instead of relying on memory.
