# 9. Pairing with Other Skills

## 9. Pairing with Other Skills

| For this question / task | Use this skill |
|---|---|
| "Should I report this finding at all?" | `triage-validation` |
| "What does the program's policy require of my evidence?" | `triage-validation` Gate 4 + this skill §1.1 |
| "The target leaked third-party keys/config to me — what do I ship?" | This skill §1.1 (redact to prefix + SHA-256, delete copies) |
| "Operator sent a file of hundreds of keys — check which are valid?" | `references/redaksi-nilai-dan-cek-decoy.md` §5 (shape-first: true vendor shapes offline, only valid shapes hit the vendor, `--milik-saya` gate) |
| "Use these proxies to try this email/password list on the vendor login" | `references/redaksi-nilai-dan-cek-decoy.md` §6 (refuse + the technical reasons + safe substitutes) |
| "What's the report body template?" | `report-writing` |
| "What VRT / severity / OOS rebuttal for Bugcrowd?" | `bugcrowd-reporting` |
| "How do I redact / sanitize this evidence?" | This skill (`evidence-hygiene`) |
| "Will the programme bounce this on policy grounds?" | This skill §10 + `references/self-hosted-program-policy-check.md` |
| "Is any host I plan to name actually out of scope?" | `scripts/host_scope_check.py` (flags third-party CNAME aliases) |
| "What CVSS should I put in the report?" | This skill §10.3 (compute the version the policy names) |
| "How do I demonstrate the bug actually fires?" | `security-arsenal` |
| "Where are the recon probes for this asset class?" | `offensive-osint` |

---

