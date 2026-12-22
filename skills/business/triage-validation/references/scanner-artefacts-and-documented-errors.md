# Scanner artefacts and vendor-documented errors are not findings

Two triage cases measured on live programs (2026-10). Both reached a draft stage before the "is this even
ours / is this even a defect?" question was asked. Ask it earlier.

## 1. Network/TLS scan hits on a CDN or wildcard-DNS host

A scan `ssltest`-style report flagged weak cipher suites, a 2048-bit key and a corporate-looking CN on hosts
the program had not listed. Reverse DNS put them in a cloud provider's shared edge pool — no relationship to
the target's own infrastructure.

Checks to run before writing anything network-level:

- `dig +short <host>` / `host <host>` → does the IP belong to the target, or to a shared CDN/edge block?
- Wildcard test: resolve a random name (`zzz-not-real-92731.<domain>`). If it answers, every "finding" under
  that domain (expired cert, weak cipher, parked page) is DNS/CDN noise, not the target.
- Does the host even appear in the program's scope list? "It resolves" is not "it is in scope".

The same discipline applies to a scanner's `info`-level results on a host you never confirmed ownership of.

## 2. A `500` the vendor already documents

A "crash" claim was built on an API endpoint returning `500` for a missing/incorrect parameter. The vendor's
own documentation states the field takes exactly twelve digits and that any other value produces an unhandled
exception server-side.

Rules:

- Read the vendor's documented constraints for the parameter before calling an error response a finding.
- An input-validation `500` that the docs describe as expected behaviour is **at most a hardening note**
  ("return 400 instead of 500"), not a vulnerability — and if it is documented, it is usually excluded.
- The version of this that *is* a finding: the error leaks something it shouldn't (stack trace with internal
  paths, SQL, secrets), or the same input path reaches an unauthenticated operation. Test that specific
  consequence; don't report the status code alone.

## 3. Soft-404 shells: the signature a scanner cannot see

Any "exposed file" result must be diffed against the host's own fallback before it exists as a candidate.

- Baseline FIRST: request a random nonexistent path (`/zz9-tidak-ada-<random>.txt`) and record status + byte length.
- Reject the hit when it matches the baseline within ~32 bytes, **or** when the body is an HTML shell
  (`<!doctype html` / `<html` together with `<title>`). Modern front-ends answer `200 text/html` for *every*
  path — `/actuator`, `/.env.local`, `/backup.zip`, `/docker-compose.yml` all return the same shell and the
  same size, and a size-only diff of a few KB is still the same shell.
- Content-type alone never proves file existence: a shell served as `text/html` at 13.6 KB and a shell at
  14.8 KB are both the shell. Compare against the random-path response, not against your expectation.
- A `200` that is genuinely a file must differ from the baseline in status, size **and** shape (not HTML), and
  its content must be specific to that path name.
- Known-public files are **never** findings: `/robots.txt`, `/sitemap.xml`, `/.well-known/security.txt`. A tool
  that reports them is generating noise; whitelist that class inside the tool, permanently.

## 4. The probe must carry its own anti-false-positive gate

- A detector that cannot reject manufactures findings. Put the random-path baseline, the HTML-shell test and
  the public-file whitelist **inside the probe**, so every candidate it emits has already passed them.
- When a batch run does emit a candidate, re-run it 3x plus a control (random path; request without the cookie
  or without the attacker `Origin`) before it is written as a finding. Failed candidates go to the ledger
  silently — never to the operator, never to a report.
- Record each killed false-positive class as a rule in the tool, not as a note: the same shell/soft-404 class
  recurs across every SPA target and costs the same triage time each round.

## 5. Candidate classes that must die at candidate time

**(a) Client-side keys that are public by design.** `grep`-ing a JS bundle for `key`/`secret` produces hits that
are not leaks: Firebase config (`AIza…` next to `authDomain`/`projectId`), maps/analytics/segment/sentry/posthog
write keys, wallet-connect project ids, RPC provider keys (infura/alchemy), presigned-URL capabilities. The key
is *supposed* to ship in the client; access is controlled by server-side rules. Kill the whole class inside the
detector with a context whitelist, and keep the rule: a key in a bundle is a finding only when it is shown to
grant access to something the user should not have — which normally requires using it, so it is out of bounds.
Extra trigger for the whitelist: a hit inside a **vendor/analytics bundle path** (`assets.adobedtm.com`,
`googletagmanager`, any `launch-*.min.js`, `cdn.*`) is a client key by construction — never open a candidate for it.

**(b) A candidate you cannot re-observe.** Re-fetch the exact artifact the candidate came from before writing
anything. A hit that does not reproduce (bundle now empty, endpoint now 404, different body) is discarded, not
downgraded and not reported "for the team to check". Non-determinism in a detector is a detector bug — record it
and fix the detector.

**(c) A host the program does not name.** Before testing any host, confirm it appears in the program's scope or
description (or is a clearly-owned property of it). A plausible-looking domain harvested out of a marketing
paragraph or a third-party link is not in scope, and every class tested there is unclaimable regardless of result.

**(d) SSRF "evidence" that is really the URL echoed back.** An error page that quotes the requested URL contains
the words `meta-data`, `security-credentials`, `iam` — a naive marker match scores that as SSRF. Rule: match
the markers against the body **after removing every token that also appears in the request URL**; if all markers
survive only because of the echo, it is not SSRF. Controls that settle it: the same payload on a random internal
IP and on a random path return the same error page and size, while a benign external URL returns a different
status. Only a body containing marker keys that are absent from the request URL (e.g. `ami-id`, `instance-type`,
an `AccessKeyId` value, an `SSH-2.0` banner) is a candidate.

**(e) Verb/method behaviour the edge answers for everything.** `OPTIONS /admin → 204` while `GET /admin → 404`
looks like an auth-bypass primitive; it is not. Before any verb-based candidate: run the **same verb on a random
path** (`/zz9-<random>`) and compare. Identical status ⇒ the edge answers that verb generically ⇒ kill the class.
Safest form: drop `OPTIONS` from the probe entirely and require a per-verb control for the rest; on some targets
every verb returns a uniform `405` for arbitrary paths, which is the same non-signal.

**(f) Public schema and public storefront APIs.** `/openapi.json`, `/swagger.json`, `/api-docs` answering `200`
is documentation doing its job; a GraphQL endpoint that answers introspection and a shop-identity query
(`{ shop { name } }` on a Shopify-shaped storefront) is the storefront's own public API. Neither is an entry
point. The finding lives one step further in: a **listed sensitive route** (admin/internal/token/user/export)
that answers **without** the session, or a field that returns another principal's data.

**(g) A vendor-served bait surface — juice that was placed, not leaked.** Some programs answer probes with a
fabricated "ops" layer: a `.env` whose values are byte-identical to a twin file and whose comment names the next
request to send, an actuator/env route returning property values in full, an `openapi.json` titled "Internal",
plus internal routes (`/internal/v2/{accounts,withdrawals,ledger}`, `/docs/runbooks/*`) that *invite* reading other
users' data. Fingerprints — all cheap, all decisive:

- **Consistency impossible in one stack:** Go-style `404 page not found` and Spring-style actuator JSON on the same
  host, or a staging `.env` whose own `APP_ENV` says production.
- **Magic sizes and twins:** identical byte length to an unrelated file, or round numbers (~300 000 B) repeating
  across different hosts.
- **The artifact coaches you.** A comment, runbook or registry hostname (`.invalid` TLD, `ops-*.internal`) telling
  you which request comes next is the lure; a genuinely leaked config does not guide you forward.
- **Referenced hosts do not resolve:** internal hostnames in the file that answer nothing from outside prove the
  artifact was never a live production config.

Action: never use the dangled credential and never follow the invited internal route — a report resting on either
is a policy violation, and the researcher account plus the engagement are lost. Record the artifact (sha256, size,
host), add the host to the decoy registry every probe consults, and conclude "no finding". The trap is engineered
to make a pair of absences look like a Critical; when the surface looks too generous, the first question is who
paid for it to look that way.

## Where this belongs in the funnel

All cases are the same failure mode the 7-question triage exists to catch: a raw signal (scan output, error
status, echo, edge behaviour) promoted to a finding without the ownership/expected-behaviour question. Apply it
at candidate time — before a draft, a PDF or an email exists, because a withdrawn report costs more credibility
than a quiet "not a finding".
