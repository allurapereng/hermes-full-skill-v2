# Hard Rules (WAJIB — no exceptions)

## Hard Rules (WAJIB — no exceptions)

**0a. ONE FINDING = ONE DRAFT = ONE PDF (operator hard rule, restated 2026-10).** Every finding gets
its **own separate draft email** with its **own complete PDF PoC attached**. Never bundle two or more
findings into a single email, and never send a finding as bare text with no PDF. If a target yields
N findings, you produce N drafts and N PDFs. Filename the PDF after the finding so it is unambiguous
which draft carries which PoC. (This is separate from, and additional to, the validate-≥3× rule:
validate first, then one self-contained draft+PDF per finding.)

**0b. IMPACT MUST BE DEMONSTRATED — the four-part reportability test (operator, 2026-10-10).**
*"draft gmail yg lengkap poc pdf nya, dgn hasil yg benar2 ada impactnya, ada demonstrated impact
dalam poc nya ... bukan berhenti di teoritis, krn wajib dibuktikan."* A finding is reportable only
when **all four** hold; fail any one and it is EXCLUDED with its reason written down:

| # | requirement | why |
|---|---|---|
| 1 | present in `passed-findings.json` | it cleared the impact gate **and** the 7-question triage gate |
| 2 | carries a **demonstrated-impact record** — `probe` (the exact action) **and** `observed` (raw, unedited output, ≥40 chars) | a claim without its raw result is theory |
| 3 | that record **re-verified CONFIRMED 3x** (`reverify.py`) | a finding that does not reproduce is not a finding |
| 4 | an impact statement saying what the observed output **proves** | `"impact: potential"` is not an impact |

Enforced by `scripts/final-deliverable.py` (ships with this skill — see that file's own
docstring for the exact `passed-findings.json` schema it expects):

```bash
python scripts/final-deliverable.py check <target_dir>          # reportability only, writes nothing
python scripts/final-deliverable.py build <target_dir> --to <vendor> --from <me>
```

It emits, per reportable finding: `poc-pdfs/<slug>.pdf` (reportlab, the structure in rule 1 below,
with a **PROOF OF CONCEPT — DEMONSTRATED IMPACT** section carrying probe + raw observed output +
"what this proves", a **Verification** block with the 3x verdict and its artefact, and a supporting-
material table) and `email-drafts/<slug>.eml` — RFC5322 with that PDF attached. `.eml` on purpose: no
OAuth token needed, inspectable byte-for-byte, importable into Gmail. **Staging is never sending.**

**When nothing qualifies it produces NOTHING — that refusal is the feature.** Manufacturing a draft
for a finding with no demonstrated impact is the phantom-evidence failure that gets reports closed
without investigation, and it is the same failure class as writing up a gate-dropped finding. Report
the negative result instead (see the negative-report guidance in `audit-execution-discipline`).

Wired into the pipeline's 0F on **both** branches (positive after `report-agent.py`, negative after
the no-findings path), so it fires automatically the moment a real finding clears the gates.

**0c. THE DRAFT BODY HAS A FIXED SHAPE — the default body baked into `scripts/stage_finding_draft.py` is
a PLACEHOLDER and MUST be replaced (operator correction, 2026-10-12).** Verbatim: *"kamu perkenalan, terus
jelaskan temuannya, tutup dgn sopan, tanpa tanya reward, kasih nama saya … jgn lupa pdf pocnya yg lengkap
dan rapi, pakai skill humanizer"*. Shipping the stub ("Hi, / Findings attached. Full technical detail…")
is a rejected deliverable even when the PDF is perfect and every verification passed. Pass `--body <file>`
with, in this order:

1. greeting, who you are, and the channel — "My name is <operator's real name>. I am an independent
   security researcher, and I am sending this report through your responsible disclosure programme at
   <policy URL>.";
2. what you found, with the exact command and the exact value it returned;
3. one sentence stating that nothing was changed and the report is not shared with anyone else;
4. a polite close offering the raw evidence / a walkthrough / to retest a fix, then the operator's
   **real name and contact address** as the signature.

Banned in the body: any reward / bounty / credit / Hall-of-Fame request, "I hope this helps", emoji, and a
handle or bare "researcher" where the operator's real name belongs (this operator: **Fauzi Susanto**,
fzsusanto@gmail.com). Run every body through the `humanizer` skill and assert it mechanically before
staging — `[t for t in ["\u2014","\u2013","delve","pivotal","leverage","seamless"] if t in body] == []`.
The PDF that rides with it must be complete and tidy: markdown → PDF → `qa_pdf_layout.py --margin-mm <m>`
must report `clean` for *every* finding (wrap long curl lines in the markdown first — an overflowing code
line is the usual offender), then re-stage the affected drafts.

**The stub is now STRUCTURALLY unreachable, not just discouraged.** `scripts/stage_finding_draft.py` takes
`--body` as a **required** argument and its loader refuses to stage a body that (a) lacks the intro /
channel / signature markers, or (b) contains a reward word (`bounty`, `reward`, `credit`, `hall of fame`,
`swag`) or an AI-ism (`delve`, `pivotal`, `leverage`, `seamless`, em/en dash). The old generic fallback
body was deleted. Skeleton to copy per finding: **`templates/disclosure-email-body.md`** — it carries the
rules, the fill-in slots, and a shipped worked example.

Lesson worth keeping: when the operator corrects an *output shape*, fix the **generator's default**, not
just the prose rule. A rule the agent can forget will be forgotten; a required argument it cannot omit
will not be. Rule 0c existed before this session and the stub still shipped — that is what "patch the
root cause" means in practice.

0. **GATE BEFORE FORMAT (pre-step — do not skip):** Before a single word of the report is written,
   run the findings through the toolkit gate and chain builder:
   ```bash
   python $TOOLKIT/shared/finding_gate.py findings.json --report REPORT-survivors.md
   python $TOOLKIT/shared/chain_builder.py findings.json --goal <impact>
   ```
   - Only findings that **survived the gate** may enter the PDF. A dropped finding is informational —
     writing it up anyway is severity inflation and it will be rejected.
   - **The gate is a keyword heuristic, not an oracle — review its verdict, never obey it blindly.**
     `finding_gate.py` scores a finding with regexes over its text, so it is wrong in BOTH directions
     (verified by reading the source, 2026-10):
     - **False POSITIVE**: `IMPACT_PATTERNS` includes `\b(pii|email|phone|address|kyc|...)\b` weighted 6.
       Two crypto findings whose text merely quoted a **contract address** scored "pii-exposure 6" and
       sailed through as REPORT, with no privacy impact at all.
     - **False NEGATIVE**: `fund-loss` (weight 10) only fires on
       `\b(funds?|balance|withdraw|transfer|mint|steal|drain)\b.{0,30}\b(unauthor\w*|arbitrar\w*|without)\b`.
       A proven on-chain reward-accounting bug — half of a funded emission window never credited to
       stakers, the matching TIMBS locked in the contract, PoC 3/3 PASS — scored 0 and was DOWNGRADED
       with "no concrete impact signal (data/funds/authz) found", because the prose said "loss of
       rewards to LPs" instead of "funds ... without authorisation".
     So: when the gate and your evidence disagree, the **evidence wins** — but state the gate's verdict
     and your disagreement explicitly in the write-up and to the operator. Never reword a finding to
     farm a keyword (that is gaming the filter), and never let a 0 score delete a PoC that passes.
   - If the gate drops everything, the correct deliverable is the one-line statement
     *"no reportable finding on this surface"* + the gate output as evidence — **not** a padded PDF.
   - Every finding in the PDF needs its PoC evidence to match the gate's recorded proof
     (screenshots / raw HTTP / tx hash). No evidence → no section.

1. **FORMAT:** Always use skill reporting format (references/reporting.md from bug-bounty skill). Structure: Title → Summary → Severity/CVSS → Steps to Reproduce → Proof of Concept → Impact → Remediation → Supporting Material.

2. **SAVE LOCALLY:** Save PDF to working directory (e.g., `/c/Users/WINDOWS10/arlo-bounty/` or project dir). Always use clear, descriptive filenames.

3. **DELIVER TO CHAT:** After generating the PDF, MUST deliver it to the SAME chat/topic where the request was made using `MEDIA:<absolute_path>` format. This means:
   - If user asks in Telegram topic X → send MEDIA: to topic X
   - If user asks in WhatsApp → send MEDIA: to WhatsApp
   - The file must be sendable/clickable, not just text output

4. **SCREENSHOTS/POC:** Reports must include evidence — screenshots (browser capture) or terminal output as POC. If browser blocked by WAF, use curl terminal output as evidence.

5. **EVIDENCE FILES:** Also create and send evidence text files (curl logs) alongside the PDF.



