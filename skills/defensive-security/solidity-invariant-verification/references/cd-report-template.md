# Consensys Diligence Report Template

Standard structure from 6 public CD audit reports (Lido V3, cETH, Denaria 2, USDi, Intuition TRUST, Monetrix practice).

## Report Sections

### 1. Executive Summary
- Overall assessment (honest, sometimes harsh)
- Key risk areas identified
- Recommendation: deploy / delay / don't deploy
- Examples: "We recommend delaying production deployment" (Lido V3), "Safe to operate within that model" (cETH)

### 2. Scope
- Exact repo + commit hash(es)
- Fix-review commits (if applicable)
- PRs reviewed during fix phase
- What's IN scope, what's OUT

### 3. System Overview
- Architecture description
- Link to protocol docs
- Key contracts and their roles

### 4. Security Specification
- 4.1 Actors (who interacts)
- 4.2 Trust Model (who is trusted, with what)
- 4.3 Security Properties (invariants that must hold)

### 5. Continuous Fuzzing (if applicable)
- Existing invariants being fuzzed
- Coverage assessment

### 6. Invariant Fuzzing
- 6.1 Architecture of fuzzing suite
- 6.2 Limitations and testing assumptions
- 6.3+ Specific invariants per component

### 7. Findings
- Severity: Critical / Major / Medium / Minor
- Status: ✓ Fixed / Acknowledged / Partially Addressed
- Each: description + code snippet + recommendation

### 8. Fix Review Findings (separate section!)
- NEW bugs found during fix verification
- Regressions from remediation

### Appendix
- Disclosure, files in scope, timeliness

## Effort Benchmarks (from reports)
- cETH: 2 auditors × 4 days = 8 person-days
- USDi: 2 auditors × 5 days = 10 person-days
- Denaria 2: 2 auditors × 3 weeks = 30 person-days
- Lido V3: 3 auditors × 10 weeks + 5 weeks fix = 225 person-days

## Audit Process Phases
1. **Scoping** (days 1-3): Define scope, trust model, objectives
2. **Initial Review** (1-10 weeks): Manual review + tools + fuzzing
3. **Fix Review** (1-5 weeks): Verify fixes, check regressions
4. **Report Finalization**: Final commit, categorize findings, publish
