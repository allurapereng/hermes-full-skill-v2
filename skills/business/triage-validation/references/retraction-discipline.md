# RETRACTION DISCIPLINE

## Operator-declared retraction (asset declared out-of-target)

A retraction the operator orders is not the same as one your own repro disproves, and the operational steps
matter more than the prose: the target stays retracted until they say otherwise.

1. **Stop the noise first.** The periodic finding alerting engine skips artefacts whose content carries a
   `RETRACTED` / `honest-zero` / `decoy` marker. Prepend a one-line marker to the source finding file(s) —
   `# ⛔ RETRACTED — <asset> bukan target; keputusan operator` — so the instant >=Low alert stops firing.
2. **Archive the ready-to-paste form, never delete it.** Move it to a retired folder with a `CATATAN.md`
   recording who retracted it and why, and update the ready-to-send list so the item is struck out, not silently
   missing. Deleting evidence makes a later re-scope (or a dispute) unrecoverable.
3. **Leave the technical evidence intact.** The finding file, raw responses and evidence/ stay where they are;
   only the marker, the archive move and the ledger note change.
4. **Log the decision in the target ledger** with the retracted asset and the still-valid assets of the same
   vendor, plus which slug would own the finding if scope later changes.
5. **Re-check the vendor's other programs on the same pass** — an asset retracted for one program is often
   in-scope for a sibling program (and vice versa). Do not re-file it into a sibling program to "rescue" it;
   ask first.

## Self-retraction (your own repro disproved the claim)

When a previously-claimed finding fails reproduction — **never silently drop it.** Document the retraction in the report's appendix. This proves to the triager that you validate your own work, and it saves them from chasing a phantom you've already disproved.

**Retraction entry template:**

```markdown
### Retracted: <finding name>

- **Original signal:** <one-line description of what looked like a bug>
- **Disproving evidence:** <concrete reproduction-step + observation that disproves it>
- **Why it looked like a bug:** <root cause of the false positive — e.g., natural marker collision, network jitter, status-code-only confidence>
- **Retraction date:** <YYYY-MM-DD>
```

**Concrete retractions from an authorized engagement — pattern reference:**

- **X-Forwarded-Proto reflection** — looked like header reflection across 4 pages; was the literal word `javascript` in SP help-link hrefs. Cause: non-unique marker.
- **Host header `:80@evil` bypass** — 200 OK on a path that normally 403s; body byte-identical to baseline (8341 bytes). Cause: status-code-only confidence; ELB Host normalisation dropped the `@evil` portion.
- **`download.aspx` file-existence oracle** — looked like a file-existence differentiator across path types; was SP's file-extension blocklist (`.ashx`/`.asmx`/`.svc`/`.config` always blocked regardless of existence). Cause: confusing server-side policy with file state.
- **`Administrator` timing leak** — single-shot 1527 ms vs ~700 ms control on Authentication.asmx Login; n=80 interleaved reproduction collapsed every group to 685-716 ms. Cause: single-sample statistical claim.

**Why this matters:** retracted findings put in an appendix demonstrate methodological honesty. Silently dropping them looks like you cherry-picked. A clean 11-finding report with a retraction appendix is more trustworthy than a 13-finding report where 2 fall apart at triage.

---

