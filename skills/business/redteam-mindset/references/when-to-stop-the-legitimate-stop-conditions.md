# When to stop (the legitimate stop conditions)

## When to stop (the legitimate stop conditions)

Only stop when:
- All in-scope assets have been actively probed (not just discovered) for top vuln classes — see "Real-engagement cadence" checklist near top of this skill
- Every confirmed vuln has been validated via 2+ techniques
- Every confirmed vuln has been swept on its sister apps
- Every blocker has been attempted via 2+ alternative vectors
- Engagement window has expired AND deliverables are documented
- Client has explicitly directed you to stop

NOT legitimate stop conditions (each of these has produced a real failure):
- "I'm tired of this target"
- "The first attempt didn't work"
- "Defenses are working" — defences working on class X says nothing about classes Y, Z
- "I documented it" — documenting a gap is not running the test
- "We've already informed the client"
- "Volume is getting high" — for an authorized engagement, the only volume question is whether each request is well-tagged and audited
- "The discipline rules say be careful" — they say be correct, not be quiet
- "The skill for this tech stack doesn't exist yet" — apply the vendor's public check matrix manually; log v1.1 gap separately
- "User chose Option X and I'm not sure if X covers Y" — if X was a full-engagement mode, Y is in scope unless the user said otherwise
- "Tool isn't installed" — `brew install`, `apt install`, direct-download → most engagement tools install in under 5 minutes
- "I'll defer to operator" — the operator authorized you to do the work. Doing the work IS the deferral they want.
- "All my findings are Low/Info and they are written up" — a Low/Info-only list is the *signature of an unfinished hunt*, not a completed engagement. Go fire the classes you never fired (correction #11).
- "I probed the API and everything returned 401" — if you used GET, you never sent the mutations. The conclusion is unearned until the verb matches the operation.
- "IDOR/authz needs an account" — if self-registration is open, register. That is the next step, not a blocker.
- "The version is banner-disclosed, so I reported the version" — a version is a lead to a CVE check, not a finding.

---

