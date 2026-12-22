## BEFORE DRAFTING: BIND THE ASSET TO THE PROGRAM (and to its status)

1. **Match the asset against the program's OWN asset list via the program API before writing a word.** A finding on
   `bitkubacademy.com` looks like it belongs to "the Bitkub program" — the API showed it listed under
   `bitkub-capital-group-holdings`, while `bitkub-blockchain-technology` (same brand, lower gate) lists only its own hosts.
   Submitting to the wrong program voids the report and burns the operator's submission budget. If the asset sits in a
   sibling program, say so in the hand-off line and address the report to the correct slug.
2. **Record the program's status and gate/cost next to the finding** in a small registry file
   (`queue/PROGRAM-STATUS.json`-style: `{program: {status, source, date, action}}`). A program that goes
   `suspended`/`closed`, or that the operator rules out of target, must immediately be flagged RETRACTED (see below).
3. **Every local report file opens with a paste-header**: program display name + submit URL + programId, gate points and
   submission cost, severity + CVSS vector, asset, and the absolute paths of the raw evidence. The operator submits by hand;
   an English body without that header costs them a search every time.

