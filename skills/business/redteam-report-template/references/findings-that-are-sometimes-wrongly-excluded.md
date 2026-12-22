## Findings that are sometimes wrongly excluded

Red-team deliverables should include — not just bug-bounty payable bugs:

- **Information disclosure that helps attack mapping** (CodeIgniter debug toolbar leaking routes, version banners on appliances) — Medium
- **User enumeration** (Microsoft OneDrive 302 vs 404 differential) — Medium
- **Pre-existing security state observations** (247 accounts already locked by external attacker; weak password policies) — Informational with stakeholder relevance
- **Defensive observations** (SOC patched our SQLi within 30 min — evidence of working detection) — Informational/positive
- **Sister-app pattern issues** (same code template across 7 apps) — Medium (multiplied blast radius)

Bug bounty would reject most of these. Red-team deliverables embrace them — the client paid for the assessment to know.

---

