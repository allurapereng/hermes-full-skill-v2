# Toolkit Calibration via Validation Test (measure your own FP rate)

## Toolkit Calibration via Validation Test (measure your own FP rate)

**To learn whether your automated toolkit is trustworthy, run it against a target you have ALREADY manually audited to a known verdict.** The gap between raw tool output and the true verdict IS your false-positive rate. This is the fastest way to calibrate judgment.

**Method:**
1. Pick a target with a firm manual verdict (e.g., Kiln V1 = 0 submittable after 14 tools + line-by-line).
2. Run the automated toolkit (custom scanners, static analysis) on it FRESH.
3. Triage EVERY raw finding into: true positive / false positive (with reason).
4. Compare toolkit verdict vs manual verdict. Agreement = calibrated. Disagreement = investigate which is wrong.

**Verified result (Kiln V1):** custom 9-module regex scanner produced 73 raw findings → 73 false positives (100% FP) → 0 true positives, matching the manual 0-finding verdict. Breakdown of the 73 FPs:
- `arbitrary-send-eth` / `unchecked-return` → FP: target is a TRUSTED protocol-deployed contract (FeeRecipient), atomic execution
- `missing-access-control` → FP: interface declarations, view/pure functions, by-design-open (deposit), or internally-validated
- `div-before-mul` → FP: regex matched text inside `/* comments */`
- `missing-events` → FP: interface stubs, delegated proxy functions, or events the regex missed

**Key lessons:**
- A regex/pattern scanner on a MATURE, well-designed protocol approaches **100% false positive**. This is EXPECTED, not a tool failure — patterns flag shapes, not bugs.
- Scanner value = fast FIRST-PASS SCREENING (access-control overview, storage layout, cross-contract map, event coverage). It is NEVER a verdict.
- Logic bugs (e.g., the Kiln exemption-consumption attack) are invisible to pattern matching — only manual line-by-line + economic reasoning finds them, and even then the economics may disprove the finding.
- **Do not present a raw scanner finding count as "bugs found."** Always triage to true positives before reporting, and state the FP rate honestly.

