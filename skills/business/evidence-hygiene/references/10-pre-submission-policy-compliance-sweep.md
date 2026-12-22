# 10. Pre-submission policy compliance sweep

## 10. Pre-submission policy compliance sweep

Run this BEFORE you polish formatting — the policy's clock may already be running, and
three of these checks change the *content* of the report, not its presentation.

1. **Deadline first.** Self-hosted programmes often clock the duty from *discovery*, e.g.
   *"vulnerabilities affecting live assets must be reported within 72 hours of discovery.
   Withholding a known vulnerability — to stockpile it, time its submission, or seek
   leverage — is a material violation."* Note the timestamp when you first *confirm* the
   finding and check that clock before spending a day on layout. A valid finding filed late
   is a policy problem.
2. **Required identifiers.** Policies mandate fields nobody volunteers: the researcher
   traffic header value (`X-Bug-Bounty: <email>` — must match your single programme
   identity) AND the **source IP(s)** used during testing. A technically perfect report can
   still be rejected for omitting these. Capture them at test time; you cannot reconstruct
   the egress IP later.
3. **The CVSS version the policy demands.** "Use the latest published CVSS version" is not
   CVSS 3.1. Compute 4.0 for anything you propose, base metrics only (policies forbid
   temporal/environmental modifiers):
   ```bash
   pip install cvss
   python -c "from cvss import CVSS4; c=CVSS4('CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N'); print(c.base_score, c.severities()[0])"
   # 6.9 Medium  — the identical finding scores 5.3 on CVSS 3.1; the version changes the tier
   ```
   A wrong-version score is a free credibility hit and a common stated basis for downgrade
   (which you then have to appeal).
4. **Verify every host you NAME resolves to the target.** Policies commonly exclude *"any
   domain that is a CNAME alias for a third-party system, or proxied through a CDN directly
   to a third-party platform"* — naming or testing one is a scope violation, not a bonus.
   Run `scripts/host_scope_check.py` over your host list and drop third-party aliases
   (CloudFront, Zendesk, vendor-specific SaaS like `api-us1.chd01.com`, external load
   balancers) before writing. First-party DNS (target → target, including a customer-looking
   name pointing at the vendor) is fine.
5. **Disclose incidental scope slips proactively, in one line.** If a broad subdomain sweep
   sent a handful of harmless GETs to hosts that turned out to be third-party aliases, say
   so: *"a small number of hosts which turned out to be third-party aliases received a
   handful of harmless GETs — 403/404, nothing retrieved — and I excluded them."* Safe
   harbour typically covers *accidental, good-faith* violations; concealment is what converts
   a slip into misconduct. Then never touch those hosts again.
6. **Consult the ineligible list BEFORE submitting**, not after the $0 verdict. These
   programmes enumerate borderline classes ("most rate-limiting issues", "software version
   disclosure / enumeration without demonstrated PII", "CSV injection", "missing security
   headers", "logout CSRF", "open redirects without impact") that close as Informative.
   If your finding sits on one of those lines, check whether the programme's
   **accepted-classes / CWE table** also contains it — an enumerated accepted class is your
   argument, and quoting their own table beats asserting severity. Watch for the internal
   contradiction (accepted `CWE-307 missing login rate limiting` vs "most rate-limiting
   issues are Informative"): the fix for that is not louder claims but framing the issue as
   *the control being disabled product-wide* with the config value as proof.
7. **Know the appeal envelope.** Typically once per report, inside a fixed window (e.g. 30
   days), on new technical evidence only — never "I believe it deserves more". Park your
   strongest unused evidence (a negative control, a second bypass path) for that window
   rather than re-filing the same report as a new submission, which is a violation.

Worked example with real numbers (payout table, ineligible list, the CWE-table
contradiction, appeal windows): `references/self-hosted-program-policy-check.md`.

---

