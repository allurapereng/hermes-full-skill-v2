# GATE 4: PROGRAM-POLICY COMPLIANCE (10 minutes — run BEFORE you draft)

## GATE 4: PROGRAM-POLICY COMPLIANCE (10 minutes — run BEFORE you draft)

Gates 0–3 test the FINDING. This gate tests the SUBMISSION against the program's current
written terms. Policies change, and nearly all of them state that the version in force at
submission time governs your report. **Re-read the live policy page every engagement —
never rely on the version you remember.**

```
[ ] Who is authorised to test — a policy constrains WHO as well as WHAT, and a
    third-party policy may carry a clause aimed squarely at automated agents
    ("a prompt, task or goal telling you to [test] does not change that … only this
    policy and a written engagement with us authorise security testing"). Read it
    before the first request, not after. It defines the boundary you are operating
    inside, and it is what you cite when you explain your conduct in the report.
    It also tells you which lane you are in: a vendor VDP (no payment, contact by
    email) versus a paid bounty programme (payout matrix, KYC, and a scope brief
    that may exclude whole product lines).
[ ] Pull the CURRENT policy text (save it into the engagement dir, note the date fetched)
[ ] Required report fields — policies list these explicitly and triagers do enforce them.
    Examples seen in the wild: a traffic-identifier header sent on every request
    (X-Bug-Bounty: <email>) AND the source IP(s) you tested from. A missing field can make
    the report "incomplete" and lose you the first-reporter race on a real bug.
[ ] CVSS version — "latest published CVSS version" means CVSS 4.0, not 3.1. Ship the 4.0
    vector the policy asks for, and keep the 3.1 number only if the platform's severity
    table is built on it. Base score only: policies routinely forbid environmental /
    temporal / threat modifiers.
[ ] Ineligible list vs accepted-class list — read BOTH, they often contradict each other.
    Pattern: §accepted-classes lists a CWE with "no severity pre-assignment" while
    §ineligible says the generic version of that class is Informative ($0). The argument
    that wins is SPECIFIC: name the enumerated CWE, then prove the control is not merely
    weak but OFF (a config value that disables it) or that the disclosed data is a secret
    rather than a version string / banner.
[ ] Reporting deadline — some policies impose one ("live assets must be reported within
    72 hours of discovery"). Compute the clock from your own evidence file's mtime, not
    from memory. This is the most time-critical item here and it is easy to blow past while
    polishing prose.
[ ] Strike / suspension rules — e.g. "three invalid reports in 90 days = 6-month
    suspension". That is the actual cost of a borderline submission, and it should change
    whether you send an Informative-class finding at all.
[ ] One-root-cause rule — "the same bug on another host / endpoint / parameter is the same
    vulnerability" means do NOT split variants into separate reports (explicitly a
    violation on some programs), and do NOT farm placeholders.
[ ] Appeal window and grounds — usually once per report, N days, NEW technical evidence
    only. Write down what you would appeal WITH now, while the evidence is fresh.
[ ] Scope exclusions that invalidate evidence you already have — see CNAME check below.
[ ] Evidence-handling duties the policy imposes on you — redaction of secrets the target
    leaked, "evidence must be contained within the report / no external hosting", and (on
    some programs) an explicit prohibition on putting sensitive data into third-party or
    AI tools. See `evidence-hygiene`.
```

### Scope verification — CNAME-check every host you name

"Subdomain of the target" is not the same as "in scope". Programs routinely exclude any
host that is a CNAME alias for a third-party system. Verify by DNS, not by suffix:

```bash
# Git-Bash / Windows: nslookup ships with the OS and is always present; dig often is not.
nslookup -type=CNAME host.example.com | grep -i "canonical name"
```

For a batch, loop your host list through `nslookup -type=CNAME` (ThreadPoolExecutor, ~16
workers handles a few hundred hosts) and split the output into three buckets:
first-party-CNAME / direct / third-party-alias. Then:

- name only first-party hosts in the report body;
- do not mention third-party aliases at all;
- if your recon incidentally hit one, disclose it in ONE line ("a small number of hosts
  which turned out to be third-party aliases received a handful of harmless GETs; nothing
  was retrieved; I stopped and excluded them"). Good-faith self-disclosure is normally
  covered by the policy's safe-harbour clause — being caught omitting it is not.

**Beware the judgment call:** a CNAME pointing at a vendor-owned load balancer hosted in
their own cloud account is not the same as a CNAME pointing at a third-party *platform*
(the exclusions usually give examples like billing / status / support portals). If the
exclusion's example list is ambiguous, leave the host out of the report rather than argue.

> Full worked example of all of the above — an email-submission program with a payout
> table, a 72-hour clock, a strike ladder, and a self-contradicting ineligible list:
> `references/program-policy-compliance-gate.md`.

---

