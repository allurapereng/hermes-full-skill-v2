## CARRY THE CONTROLS AND THE LIMITS INSIDE THE BODY

A triager must be able to see what was tested **and what was not** without leaving the report:

- Print the **CONTROL(S)** you ran, with their different outcomes (`Bearer x → 401 "jwt malformed"`,
  `guarded resolver → Access denied`, `random id → null`). Controls are what turn a symptom into a finding.
- Print an **HONEST LIMITS** block: classes not tested, blockers (WAF/IP ban, no test account), and any class you expect
  the program to consider out-of-scope. Then put the OOS question IN the body — one sentence asking the triager to confirm;
  it lets them close fast instead of spending triage time, and it protects the account when the answer is "OOS".
- When the target was written to during testing (cache entry, counter, view, benign marker), add a one-paragraph
  **disclosure note**: what was written, what you tried in order to restore it, and the final state. Silence about a
  write you performed is worse than the write.

