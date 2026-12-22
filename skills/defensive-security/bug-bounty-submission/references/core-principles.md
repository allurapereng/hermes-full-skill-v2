# Core Principles

## Core Principles

1. **Verify on-chain BEFORE writing the report.** A report claiming a bug that doesn't reproduce on the deployed contract gets rejected as invalid. Always confirm the vulnerable code path is actually live (see Verification section).
2. **Calibrate severity HONESTLY.** Overclaiming CRITICAL for a HIGH bug gets downgraded by the triager and damages credibility. Underclaiming leaves money on the table. Match the platform's severity definitions.
3. **Match the platform's category taxonomy EXACTLY.** Platforms have fixed category dropdowns. Pick the closest fit from what's available — never force a wrong category. A wrong category can route the report to the wrong triager or get it rejected.
4. **One bug, one report.** Don't bundle multiple findings. Each gets its own submission.
5. **Deliver the report as PASTE-READY TEXT IN CHAT — never as a ZIP as the primary artifact.** The
   operator reviews and files submissions himself, reading this chat; he has explicitly asked for the
   report rendered inline, field by field, so he can select-and-paste straight into the platform form.
   Local files (PoC `.sol`, raw evidence, ledger) stay on disk and are listed as attachment paths —
   offer a bundle only if he asks for one. A zip he has to download and unpack is work handed back to
   him, not a deliverable.
6. **State the honest limit inside the report itself.** Every report carries one line naming what is
   proven vs unproven (e.g. "escalation tested and disproven", "impact conditional on redemption").
   Self-downgrading a severity before submission costs nothing; a triager downgrade costs credibility.

