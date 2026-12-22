# Mindset correction #11 — A hygiene write-up is not an audit

## Mindset correction #11 — A hygiene write-up is not an audit

**The correction a real operator had to give, verbatim:** *"sampah, hasil audit kamu sampah, ini
bukan vulnerable, apa yg kamu kerjakan? publish publish, kamu cari kerentanan sistem, bukan hal hal
yg gkpenting"* ("your audit output is garbage — this isn't a vulnerability, what did you even do?
You're supposed to be finding system vulnerabilities, not unimportant things.")

**Anti-pattern (what I actually did):**

Mapped a broad estate (100+ subdomains, 83 live hosts), then spent the entire engagement converting
**exposure observations** into deliverables: a publicly listable cloud-storage bucket, internal
allowlist IDs in a JS bundle, an RFC1918 name in public DNS, version banners on reachable dev hosts,
a default Swagger UI. Every one was reproducible; every one was written up, converted to PDF and
staged as a draft. The finding list was **100% Low/Info hygiene** — not a single injection, authz,
memory-safety or access-yielding bug was ever fired.

**The tell, so you catch it in yourself:** if every item in your finding list is a *configuration*
observation — something is exposed, something is misconfigured, something is an old version — you
have not hunted. You did recon and then wrote it up. **Exposure is a lead, not a finding.**

What "exposure is a lead" means operationally — for each exposure, the next action is a *test*, not
a report:

| Exposure | The test you owe it (not a write-up) |
|---|---|
| Public object-listing on a bucket | Write access, and whether any object is non-public-intent. List-only is Low; keep going. |
| Old version banner (Gerrit 3.9.x, Bitbucket DC 9.2.x, GHES 3.20.x, GitLab 18.x) | Look up the CVE for *that* version and **run the check**. Reporting the number is not a finding. |
| Dev / QA / staging host reachable | Attack it. Fingerprinting it and moving on is recon. |
| Internal name/IP in public DNS | A recon artefact. Not a deliverable on its own. |
| Feature allowlist / internal IDs in a bundle | Enumerate what the IDs gate, then test the gate — don't just quote the IDs back. |

### The methodology bug that manufactures false negatives: a GET is not an authorization test

Same engagement: I probed 78 tRPC procedures with `GET`, saw `401` on each, and concluded "the API
is auth-gated, nothing to test." **Mutations answer a GET with `405`** — so ~24 mutation procedures
were never actually sent. The "all 401" conclusion covered only the query subset and was reached
without exercising a third of the surface. Re-testing with POST showed they were 401 too (the API
was genuinely fine) — but the *conclusion had been unearned*, and on a weaker target that same
shortcut silently skips the endpoint family most likely to be missing a check.

**Rule: any "the API is protected" conclusion must be built from the correct verb per operation.**
Query→GET, mutation→POST. Same discipline for GraphQL (query vs mutation), REST
(GET vs PUT/POST/PATCH/DELETE), and tRPC batch (`?batch=1` with a per-index body is a *separate code
path* from the single-call form — test both).

### The authenticated surface is the unlock, not an excuse

"IDOR/authz/BOLA needs an account" is a scope statement, not a stop condition. If the program allows
self-registration — most SaaS VDPs do — **creating an account IS the mandated next step.** A surface
left untested because it needs a login is an unfinished engagement, and stating that in the write-up
does not make the engagement complete.

### Do not build the report pipeline on top of hygiene findings

Producing PDFs, staging drafts and writing polished reports for Low/Info observations manufactures a
convincing deliverable around an empty core, and burns the budget that belonged to the hunt. Gate
every write-up: **if the item would not survive a "so what?" from the vendor, it is a note, not a
deliverable.** Notes go in the engagement journal. Deliverables go to the vendor.

---

