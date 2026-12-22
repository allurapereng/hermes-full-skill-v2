# HackenProof Form Field-by-Field Workflow

## HackenProof Form Field-by-Field Workflow

**User will ask for each field sequentially. Provide copy-paste-ready content for each.**

When the user is filling out a HackenProof submission form, guide them field by field:

| Step | Field | What to provide |
|------|-------|-----------------|
| 1 | **Category** | Pick from their dropdown. For smart contract logic flaws: **"Business Logic Errors"**. For missing refund/payment issues: **"Business Logic Errors"**. Never pick web/mobile categories for smart contract bugs. |
| 2 | **Title** | `<function>() <bug class> — <impact>`. E.g. `Overpayment in mintNFTs() Not Refunded — Excess ETH Extractable by Owner`. Keep under 100 chars. |
| 3 | **Vulnerability Details** | Root cause + vulnerable code snippet + what's missing + on-chain confirmation. Use code blocks. Show the exact `require()` or logic that's wrong. Show what SHOULD exist but doesn't. Include on-chain state (contract balance, sale status, supply). |
| 4 | **Validation Steps** | Step-by-step: (1) setup Foundry project, (2) install deps, (3) copy source + PoC, (4) run command, (5) expected output. Include the EXACT `forge test` command and expected PASS output. |
| 5 | **PoC** | Provide as `.sol` file. Self-contained Foundry test with `// PROOF 1/2/3/4` comments. Include both attack test AND control test (exact payment works). |
| 6 | **Delivery** | Post the whole report as **plain text in chat**, field by field (Title / Severity / Category / Description / Impact / Steps / PoC / Fix), ready to copy-paste. List local artifact paths as attachments; do NOT make a ZIP the deliverable unless he asks. |

**Confirmed case (UACatsDivision, NOT APPLICABLE):** 86-line ERC721 mint contract. Ran all 10+ tools. Result: 0 HIGH, 0 MEDIUM, 2 LOW (overpayment + no refund), 2 INFO. Submitted LOW "overpayment not refunded" → **REJECTED as Not Applicable**. Triager: "the >= check is intentional, no external attacker can force a victim to overpay, this is a design choice, matches an established family of reports closed as N/A." **DAMAGED reputation on HackenProof.** Lesson: (1) never submit "user error" as vulnerability, (2) check for "established family of reports" before submitting, (3) quick-triage simple contracts in 15 min and PIVOT.

**Confirmed case (Basin/Beanstalk, Immunefi, PAID):** Donation/inflation attack via public `sync()` function that reads `balanceOf()`. HIGH severity. First paid bounty. Lesson: novel attack vector on balanceOf-based accounting = high value.

**Confirmed case (Flying Tulip, Sherlock #248, PAID):** Spark vault withdrawal caps lock 35-48% of PUT collateral ($7.7M affected). MEDIUM severity. Second paid bounty. Lesson: integration-layer bugs (external vault caps + undocumented strategy swap) are invisible from code-level audit alone.

