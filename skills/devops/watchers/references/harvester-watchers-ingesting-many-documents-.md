# Harvester watchers (ingesting many documents, not just alerting)

## Harvester watchers (ingesting many documents, not just alerting)

A watcher that builds a knowledge base (skill/soul/prompt corpora, advisories, PoCs) needs three extra rules beyond "alert on new".

1. **`new = 0` is a valid, healthy result — prove it by hash, not by count.** A saturated corpus returns zero new items pass after pass. Confirm the watcher is alive by re-running twice and comparing a `sha256` of its output digest: byte-identical means the dedup layer works and the pool is exhausted, not that the job died. Reporting "scraper broken" off a zero count sends the next session hunting a non-bug.
2. **Filter junk at INGEST, and re-filter the store on a schedule.** Low-value documents (template/`LICENSE`/`CHANGELOG`/`README`-of-assets files, empty pages, entries with the lowest usefulness score) dilute a knowledge base and make it unreadable. Apply a score threshold at write time, then keep a small idempotent cleaner script that re-reads the digest and drops offenders — run it on its own timer (`*/30`), log how many it dropped, and make it a no-op when nothing changes. A counter printed in the digest header goes stale after cleaning — recompute it in the writer, or accept the mismatch knowingly rather than silently.
3. **Rotate the query set and raise per-pass quotas once the pool saturates.** A fixed list of search terms/topics/dorks exhausts its candidate pool in one or two passes. Resume value comes from (a) rotating a slice of the query set per run seeded by date or run counter, (b) adding new topics when the pool empties, and (c) raising candidate/tree quotas — otherwise the watcher reports `new = 0` forever while looking healthy.

Also: log blocked sources as data, never as crashes. A provider that answers `202`/`403`/`429` from a given egress (search engines in particular) is a recorded limitation; the run should continue on the remaining sources and note which were skipped.

