# THE 7-QUESTION GATE

## THE 7-QUESTION GATE

Ask IN ORDER. One wrong answer = STOP immediately.

---

### Q1: Can an attacker use this RIGHT NOW, step by step?

Complete this template:
```
1. Setup:   I need [own account / another user's ID / no account]
2. Request: [exact HTTP method, URL, headers, body — copy-paste ready]
3. Result:  I can [read / modify / delete] [exact data shown in response]
4. Impact:  The real-world consequence is [account takeover / PII read / money stolen]
5. Cost:    Time: [X minutes], Capital: [$0 / $X subscription required]
```

**If you CANNOT write step 2 as a real HTTP request → KILL IT.**

---

### Q2: Is the impact on the program's accepted impact list?

Go to the program page. Find "Vulnerability Types" or "Out of Scope."

Common tiers:
- **Critical**: Any-user ATO without interaction, RCE, SQLi with data exfil, admin auth bypass
- **High**: Mass PII exfil, privilege escalation, internal SSRF with data, stored XSS all users
- **Medium**: IDOR on specific user non-critical data, XSS on sensitive page requiring click
- **Low**: Non-sensitive info disclosure, clickjacking with PoC

**If your bug maps to a listed exclusion → KILL IT.**

---

### Q3: Is the root cause in an in-scope asset?

Confirm:
- Vulnerable domain is on the in-scope list (not `*.internal.target.com`)
- It's a production asset (not staging/dev unless explicitly in scope)
- It's not a third-party service the company just uses (not Stripe, Salesforce, Google Auth)

**If out-of-scope → KILL IT.**

---

### Q4: Does it require privileged access that an attacker can't realistically get?

- "Admin can do X" = centralization risk = **KILL IT** (on 99% of programs)
- "Non-admin can do X that only admin should do" = valid
- "Requires physical access / MFA device" = usually invalid
- "Requires compromised victim account to work" = questionable, low severity at best

---

### Q5: Is this already known or accepted behavior?

Search:
1. Program's HackerOne/Bugcrowd disclosed reports: Ctrl+F endpoint name + bug class
2. GitHub issues on target repo: `is:issue label:security ENDPOINT_NAME`
3. Changelog/CHANGELOG.md — does it mention this behavior?
4. API docs / design docs — is it documented as intended?

5. The response's own machine-readable fields — a `deprecation` / `deprecatedAt` /
   `sunsetAt` / `successor` block, `Deprecation` or `Sunset` HTTP headers, or a
   `Link: rel="deprecation"`. A service that advertises its own retirement is telling
   you the old behaviour is intended, not broken.
6. The auth model for that endpoint version — if the vendor publishes a migration
   guide to the newer version, the unauthenticated old version is a deliberate
   transition, not a gap.
7. Release notes / API changelog for the endpoint version under test.

**If acknowledged/design decision → KILL IT.**

**The endpoint-version-downgrade false positive.** A deprecated endpoint still open
while its successor demands a key looks exactly like an access-control gap. It is
usually a scheduled migration. Real case: `GET /requests/v2` returned bulk
cross-chain transaction records unauthenticated while `/requests/v3` correctly
required `x-api-key` — until the *same response* carried
`{"deprecation":{"message":"…v2 is deprecated. Migrate to v3…","sunsetAt":"2026-11-24",
"successor":"…/requests/v3","migrationGuide":"…"}}`. Documented, throttled on purpose
(which also explains the 429s), and dated for retirement. Not a vulnerability.
**Read the whole response body before you read the status code.**

**Corroborate tool output before it becomes a finding.** A third-party checker's
verdict is a lead, not evidence. A mail/DNS analyser reported a zone's DNSSEC as
broken (parent DS published, no signed DNSKEY) — which would SERVFAIL every
validating resolver, a serious finding. One independent check disproved it: the DS
*and* the DNSKEY both resolved, and a DNS-over-HTTPS query returned `AD: true`
(authenticated data), i.e. DNSSEC validates cleanly. Before reporting any tool
verdict, confirm it against a second independent source — a different resolver or
protocol, the raw record, or a live transaction — and if the two disagree, the tool
is wrong until proven otherwise. This also applies to a scanner's *negative* result:
an empty finding set can mean the scan never reached the target.

**Probe the data source with a CONTROL address before you believe an anomalous value.**
A sweep that reads a value per address will happily report a number that is not real. Real
case: a per-chain native-balance sweep showed one chain holding ~4.2e57 tokens — impossible,
and exactly the shape of a "contract drained / minted out of nowhere" Critical. Querying a
second, deliberately-meaningless address on the same endpoint returned the **identical**
value, which means the RPC serves a mock/placeholder for every address and the number
carries no information at all. One extra request killed a fabricated Critical.

Rule: on any sweep that reads state from a third-party endpoint, include a control whose
correct answer you already know (a burn address, a random address, a known-zero slot). If
the control returns the interesting value too, the *endpoint* is broken and there is no
finding. Same reflex as the tool-corroboration rule above, applied to raw RPC/API reads
rather than to a scanner verdict.

**Sharper form: if YOU invented the input, an answer about it is not evidence about the system.**
The control rule above catches an endpoint that serves placeholders. This one catches the
opposite mistake — reading signal into a value that is only a function of your own made-up
argument.

Real case: an on-chain sweep queried a per-gauge weight for ~11 addresses lifted from a
frontend bundle. All returned `0`, while the protocol's global `total_weight` read non-zero —
which is exactly the shape of "total weight is unsupported by any gauge", a serious accounting
claim. But the addresses were **guesses** (pool addresses where gauge addresses were needed),
and `weights(x) == 0` is the *correct* answer for a wrong `x`. Nothing was measured about the
protocol at all.

The tell: **your input set was fabricated, not observed.** Before believing any per-item
result, confirm you obtained the item identifiers from the system itself (its own registry,
an enumerating view, a transaction), not from inference. If you cannot enumerate the real
keys, the honest output is "could not enumerate — not tested", never a silent zero that
reads as a finding. Same discipline as the control address, one step earlier: validate your
*population*, not just your single control.

Corollary for contract work: a probe that aborts, or a value that looks like a serious bug,
is **your harness until proven otherwise** — wrong build settings, an input outside the
protocol's declared domain, a misread tuple slot or flag. Copy the target's build config,
stay inside its domain, and write the control as a call you expect to *succeed*. Then try to
destroy the hypothesis by execution rather than confirm it by reading. See
`web3-audit` → "The harness-fault reflex".

---

### Q6: Can you prove impact beyond "technically possible"?

- XSS → show actual cookie theft or session hijack, not just `alert(1)` or `alert(document.domain)`
- SSRF → hit an internal endpoint that returns data, not just DNS ping
- SQLi → show actual data exfil from a real table, not just error message
- IDOR → show actual other-user's data in response, not just a 200 status code

**If you can only show "technically possible" → DOWNGRADE severity, not kill.**

---

### Q7: Is this a known-invalid bug class?

Check the NEVER SUBMIT list below. If it's on this list without a chain → **KILL IT.**

---

