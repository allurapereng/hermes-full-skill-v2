# Deliverable integrity — identity, version hygiene, cross-artifact agreement

## Deliverable integrity — identity, version hygiene, cross-artifact agreement

### Identity / contact block: never leak another platform's alias

Operator correction, 2026-10: *"kok ad tulisan bugcrowdninja? ini an self host"*.

- A **platform-specific alias** (e.g. `mrfz@bugcrowdninja.com`, which exists for Bugcrowd) must NOT
  appear in a report for a **self-hosted / vendor-direct** program. It signals the wrong taxonomy and
  makes the triager question where the report is coming from.
- Default to the operator's **own established convention for that program**. Their prior reports are
  the reference: if those carry name + role and no address, match that. Do not add an email just
  because a template has a contact field.
- **Check every artifact, not just the body.** That one string is also pushed into the PDF canvas
  header/footer on *every* page, so a single constant fixes — or breaks — all of them. Grep the built
  PDF for `@` and for the platform name before delivering.
- If a reply address is genuinely needed, ask which address to use **for that program**. Bugcrowd
  alias, personal mail, and program-specific mail are not interchangeable.

### Version hygiene: if the operator has NOT submitted yet, ship ONE clean version

Operator correction, 2026-10: *"jgn ad koreksi segla macam, samakan dgn video, sy blm submit,
jd msh aman"*. Two situations, two different artefacts:

| Situation | What to produce |
|---|---|
| Already submitted / the vendor holds the old one | Explicit **correction framing is correct** — state what changed and why so the triager can re-verify |
| **Nothing submitted yet** | A single clean document stating the corrected facts as plain truth. **No** "correction", "corrected", "previous version", "previous submission", "erratum", "originally", "was changed", "no longer" — not in the subtitle, not as a section, not in metadata |

Mechanics for the clean case:

1. **Rewrite, don't annotate.** Delete the wrong value entirely instead of adding prose that explains it.
2. **Grep the built PDF for the forbidden words** plus the superseded value itself. Any hit means the
   rewrite is incomplete.
3. **Drop version suffixes** from the filename once it is the only version — `-v2` in a filename is a
   tell that a v1 is still sitting somewhere.
4. **Move superseded PDF/MP4 into `superseded/`** the moment a replacement exists. Side by side, the
   operator ships the wrong file.
5. **PDF and video share one basename** — they are a single deliverable.

### Cross-artifact agreement: every claim must appear in both

Any statement in the written report must be something the video also shows, and vice versa. A video
demonstrating a different URL / chain / parameter than the PDF describes is **worse than no video** —
it invites the triager to distrust both. Before delivering, walk the report's numbered steps and tick
off the segment that proves each one. If a step cannot be shown live, cut the claim or list it
explicitly under "Not claimed" (the Proven/Not-claimed table pattern in the gold-standard structure).

When the video reveals the report's steps are wrong, the operator usually needs **three** things, not
one — ask which they want, and default to all three:

1. the **regenerated clean PDF** (see version hygiene above),
2. the **video**, and
3. a **corrected-steps summary** — a plain-text, copy-pasteable block containing the corrected
   reproduction steps, the control tests, the artifacts to revoke, and a one-line note of what
   changed. The operator pastes it into the submission form / a triager reply; it is not a PDF.

Deliver (3) as a `.txt` in the same folder so it can be pasted without reformatting. Say plainly in
the reply which URLs/values changed and why — the operator may have **not** submitted yet, in which
case the summary silently fixes their draft before it goes out.

For the video side of this — routes, assembly, ffmpeg/Playwright pitfalls, vision-free verification,
and the live-target safety rails — see `references/video-poc-production.md`.

### ⛔ Every staged draft needs an explicit unique `Message-ID` — the REST path replaces drafts too

Hit live 2026-10-13 (Arrakis engagement, 2 findings). Finding F1 was staged through the Gmail **REST**
API (`users().drafts().create()`), read back, verified — attachment hash matched, `To:` correct.
Finding F2 was staged minutes later by the same code. F1 was **gone**: `drafts().list()` returned
exactly one draft. No error on either `create()`.

The `Message-ID` warning elsewhere in the library is written up as an IMAP `append` problem. **It is
not IMAP-specific.** `EmailMessage()` does not add a `Message-ID`, and Gmail treats an appended message
without one as a *revision of the previously appended draft*. `scripts/stage_finding_draft.py` had the
same hole and now sets it itself:

```python
from email.utils import make_msgid, formatdate
msg["Message-ID"] = make_msgid(domain="report.local")   # unique per draft — REQUIRED on REST too
msg["Date"] = formatdate(localtime=True)
```

Two corollaries, both of which cost time in that session:

- **Stage N drafts, THEN assert N live subjects in one pass.** The natural "stage one → verify one"
  loop passes for every draft and still misses the loss, because the victim is only destroyed when the
  *next* draft lands. Count by subject across the whole batch after staging, never per-draft alone.
- **`Message-ID: NONE` in the `format="metadata"` read-back is NOT a missing header.** After the fix
  the metadata view still showed `MSGID: NONE` — Gmail normalises an API-created draft. The
  authoritative proof is one draft per subject plus `sha256(attachment) == sha256(local pdf)` read back
  through `messages().attachments().get()`. Do not re-stage a draft that is already correct.
- **`drafts.list()` can return ZERO drafts while the draft demonstrably exists — never trust it as the
  existence check** (hit live 2026-10-13, Oh Dear). Stager reported `DRAFT r1856229749558253171
  VERIFIED`, but both `drafts.list()` and `drafts.list(q='subject:"…"')` returned `0`, which reads like
  the staging was lost. `drafts.get(id=…)` returned the full raw message and the attachment sha matched,
  so the draft was fine — only the listing index was empty. The reliable batch assertion is
  `messages().list(labelIds=['DRAFT'])`, then decode each `raw` and count by subject. In that run it
  showed 23 total drafts, exactly 1 for the finding. Rule unchanged: stage N, then assert N in ONE pass
  over `labelIds=['DRAFT']` — but run the assertion on messages, not on drafts.list.

Full transcript and the second trap in the same helper (the rule-0c body validator rejecting the word
`bounty`): `reportlab-security-pdf` → `references/gmail-message-id-rest-path.md`.

### Re-running the stager must not resurrect a draft the operator already sent

The staging script is re-run once per new finding, so it must be safe to run repeatedly against
a mailbox where earlier findings have already shipped. Operator caught this 2026-10-08: after they
said *"f3 sudah sy kirim"*, a re-run **created a second draft** for that same finding.

- **A tracked draft id returning 404 does NOT mean "lose the draft and remake it".** In Gmail a
  draft disappears from `drafts/` precisely because it was **sent**. Recreating it silently leaves
  a duplicate of content the vendor already has — and the operator may ship it twice.
- So: on 404, **recreate but mark it loudly** (`recreated_after_missing: true`, printed as a
  distinct `RECREATED: tracked draft was missing (already sent?)` line in the run output), rather
  than treating it as a routine create.
- **Add a duplicate sweep after staging** — list every matching draft and count by attachment
  filename; any filename appearing more than once is flagged. This is the safety net that catches
  the case the per-finding known-id check cannot see.

```python
by = defaultdict(list)
for c in api(".../drafts?q=" + quote('"<subject-stem>"')):
    m = message_from_bytes(b64urlsafe_b64decode(raw(draft_id)["message"]["raw"]))
    for p in m.walk():
        if p.get_filename():
            by[p.get_filename()].append(c["id"])
for fn, ids in sorted(by.items()):
    print(f"{fn:<46} {len(ids)}x {ids}" + ("  <-- DUPLICATE" if len(ids) > 1 else ""))
```

- **Do not delete the redundant draft to clean up.** The operator owns the mailbox and may have
  already acted on it. Flag it and let them decide — deleting without asking is the kind of
  irreversible action that needs a confirmation, and a stale duplicate is cheap next to a
  wrongly-deleted draft.

Note the distinction from the version-hygiene rule above: that one is about the *artefact* being
superseded and moving files to `superseded/`. This one is about the *transport* — a draft that is
gone from `drafts/` is gone because it shipped, not because it needs rebuilding.



