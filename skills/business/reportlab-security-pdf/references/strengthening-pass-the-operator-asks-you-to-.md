# STRENGTHENING PASS — the operator asks you to deepen findings you already staged

## STRENGTHENING PASS — the operator asks you to deepen findings you already staged

Operator request, 2026-10-11 (aekktn engagement), verbatim: *"kalau ada hal yg memperkuat temuan
diatas, kamu tambahkan k draft gmailnya, pastikan berdampak pada user, dana, sistem, dan keuangan"*.

Read that precisely, because it is **not** a request for new findings and **not** a request for new
drafts. It is: go find more evidence for the findings that exist, and fold it into the drafts already
staged — and the evidence has to land on one of the four impact axes the operator names.

**The four axes, and what counts as evidence for each.** The operator works in Indonesian; the axes are
his words and they are the triage language he wants the impact written in:

| axis | what proves it | example that landed (aekktn) |
|---|---|---|
| **user** (pengguna) | a named page/flow a real person uses breaks, or their data leaks | patient-facing on-call page (`bereitschaftsdienst`) returns 503 over IPv6 → a caller on an IPv6-only mobile link cannot get the doctor's number |
| **dana / keuangan** (money, finance) | the data or the control feeds a fraud/abuse chain with a value figure | 1 315 practitioners with 422 mobile numbers, obtainable in 1 request → the target list for invoice/callback fraud against practices |
| **sistem** (system) | the mechanism is broader than the one endpoint, or it changes what the server does | the token is skipped by the **whole RPC layer** (a second endpoint returns session state with no token), and the same layer answers a plain GET with a foreign `Origin` |

A strengthening claim that cannot be assigned to one of these is padding — drop it.

**Where it goes (never a new draft, never a merge):**

- New section **`4b. Supporting evidence`** after the existing "4. Observed result", containing the
  paste-ready transcript of the new proof.
- An added impact paragraph (`impact_extra`) after "5. Impact" when the new evidence is an argument
  rather than a command.
- If the new evidence reveals a *separate root cause*, it is a **new finding with its own draft and its
  own PDF** — RULE 0 is not suspended by a strengthening pass. (In this session the strengthening pass
  did surface genuinely new findings, and they were staged as their own drafts, not appended.)
- Update the boundary section if the new work narrows what is still unproven; a stronger report usually
  means a *smaller* honest gap, not a bigger claim.

**Method — hunt for impact evidence, never for volume.** The pattern that produced all of the above in
~30 minutes: (1) enumerate every route/host/verb of the surface already touched and diff their
behaviour; (2) take each finding's own endpoint and vary *how* it is called (GET vs POST, with/without
body, with a foreign `Origin`/`Referer`, alternate route spellings) — request-shape variation is what
turns "this endpoint has a bug" into "this layer has a bug"; (3) count the real-world objects the
finding touches (rows, numbers, pages, hosts) rather than describing them qualitatively.

**Bounded load measurement for an availability finding — do this and stop.** When the finding is a
per-request cost (a slow handler, a thread held open), the honest way to show it matters without
attacking a live public service:

```
probe a harmless GET on the same server  ->  BEFORE, DURING, AFTER
burst: N small concurrent requests (N=6), then stop
report: burst wall time, and the probe timings
```

Observed in this session: 6 concurrent rejected logins all completed in 16.0 s wall clock — i.e. served
in **parallel, not queued** — while the same-host probe held 0.82 s before / 0.85–0.90 s during / 0.85 s
after. Two things that make this defensible: state the total extra load in the report (*"6 requests +
5 GETs, less than one browser loading the page"*), and say plainly that you stopped deliberately because
locating the exhaustion threshold means degrading a live service. **Never** escalate to finding the
threshold. If the site had degraded, the write-up changes from "per-request cost" to "I broke it", which
is a different and much worse deliverable.

**Close the loop — a strengthened PDF is a CHANGED PDF, so the draft is now stale.** Per finding:
rebuild → `pdf_layout_check.py --tokens` must be `problems=0` → re-run the entity / literal-markup /
non-English scans → **re-stage the draft** → verify attachment `%PDF-` + sha256 against the local file.
Then re-count drafts and assert one per subject (rule 17). Full recipe with the evidence transcripts:
`references/strengthening-an-existing-finding.md`.

Proven workflow for building triager-ready PDFs (Bugcrowd/H1 style) that survive review feedback. Each lesson below came from an actual delivery whose reviewer/user rejected the first draft — fix them BEFORE generating, then VERIFY after.

