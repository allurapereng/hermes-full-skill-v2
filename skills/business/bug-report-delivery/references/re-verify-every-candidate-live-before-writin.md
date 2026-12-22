# ⚠️ Re-verify every candidate LIVE before writing — drop what does not survive (edge-vs-origin trap)

## ⚠️ Re-verify every candidate LIVE before writing — drop what does not survive (edge-vs-origin trap)

A finding "found" during recon can evaporate on a second pass. Re-run the probe, capture verbatim
**dated** output, and only then write it up. The single most common way a phantom finding survives
into a PDF is attributing an **edge/CDN** response to the **origin**.

Concrete trap (2026-10, synology.com self-hosted VDP):

- `405 Not Allowed` on `TRACE /api/profile` looked like framework/route+method disclosure. On re-test
  the response carried `X-Cache: Error from cloudfront` and `X-Amz-Cf-Pop: SIN2-P9` — the **edge**
  answered, not the origin. That is standard CDN behaviour, not origin disclosure, and not a finding.
- The `404` for `DELETE /c2/api/v1/...` returned body `404 page not found` (Go-style), no framework
  signature either — so the whole "framework disclosure" candidate collapsed.
- **Rule:** before calling a 404/405 "framework / route / method disclosure", attribute the response
  to a layer. Inspect `Server`, `X-Cache`, `X-Amz-Cf-Pop`, `CF-Ray`, `Via`, `X-Powered-By`. If an
  edge produced it, it is not origin behaviour — drop it.

Apply the same discipline to every candidate: a header / CSP / hostname / storage-state observation
that cannot be reproduced on a fresh run is NOT a finding. Drop it, and name it in the report's
**"Negative Tests / What I Explicitly Excluded"** section with the reason — an honest exclusion list
is stronger than a padded report, and it pre-empts the triager's "did you check X?".

**A public repo / OSS snapshot is a hypothesis generator, not the deployed code. One live probe per claim, before the draft.** The clone you review is usually months-to-years behind the build in production, and the deployed build is where the validations live. Verified on pay.blink.sv (2026-10-12): the public Galoy snapshot's `POST /api/lnurl-proxy` had **no session check** and interpolated an attacker-supplied `callback` URL with **no origin validation**, relaying the upstream body back to the caller — a textbook unauthenticated read-SSRF on paper. Live, the same route produced three *different* error messages that expose a hardening the repo does not contain: a public JSON `lnurl` really was fetched (`Not a properly configured lnurl withdraw tag`), `http://169.254.169.254/…`, `http://127.0.0.1:3000/…` and `http://10.0.0.1/` were rejected in <1.1 s (`Invalid lnurl` — blocked at validation, not at fetch), and any callback whose host differed from the lnurl host got `Invalid callback URL`, including the userinfo bypass `https://paste.rs@httpbin.org/json`. Shipping the repo-derived chain would have been a phantom finding.

The mechanic to reuse: when source says "no validation", **read the server's own error strings as the deployed policy** — send the valid case, a private-IP case, and an off-origin case, and keep the matrix (status + body + latency per case) as the evidence. A fast uniform rejection = validator; a slow/partial one = real fetch. The candidate then goes into the exclusion list with its matrix, and the report gets stronger for it.

When only **one** low/informational candidate survives, ship exactly that one. Do not inflate the
count to satisfy "one draft per finding" — say which candidates you dropped and why. If the survivor
is informational-grade, flag it once to the operator (the skill's own gate says informational →
SKIP, and submitting noise damages reputation) and let them choose; then stage the single draft and
PDF regardless.



