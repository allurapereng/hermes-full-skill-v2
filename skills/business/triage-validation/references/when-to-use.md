# When to Use

## When to Use
Finding validation before writing any report — 7-Question Gate (all 7 questions), 5 pre-submission gates incl. program-policy compliance (CVSS version currency, required report fields, reporting deadline, strike rules, CNAME scope check), always-rejected list, conditionally valid with chain table, CVSS 3.1 quick reference, severity decision guide, report title formula, 60-second pre-submit checklist. Use BEFORE writing any report. One wrong answer = kill the finding and move on. Saves N/A ratio.


> **⚙️ MECHANICALLY ENFORCED (2026-10).** The 7-Question Gate below is no longer advisory: the
> orchestrator runs `triage_gate.py` between 0E and 0F and **blocks** any finding that does not answer
> YES to all 7. Its output is `triage.json` + `passed-findings.json`; the report is fed **only** from
> `passed-findings.json`, and 0 PASS ⇒ an explicit NEGATIVE report (never a fake "no findings" shell).
> The regex gate encodes these questions; if it mis-judges a real finding, the `triage.json` per-question
> answers are the audit trail to correct it.

One wrong answer = STOP **this finding**. Kill **the finding**. Move on **to the next test class**.

> **Scope of "STOP" in this skill:** This skill's gates kill INDIVIDUAL FINDINGS that fail validation. They do NOT authorize stopping the engagement. Killing a finding via the 7-Question Gate just means *that finding* doesn't get submitted — every other test class in the engagement is still pending. See `redteam-mindset` "DO NOT STOP primary directive" for the coverage-axis rule.

> "N/A hurts your validity ratio. Informative is neutral. Only submit what passes all 7 questions."

---

