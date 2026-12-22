# Quota discipline for write-side loops (registering, submitting, posting)

## Quota discipline for write-side loops (registering, submitting, posting)

Loops that POST to a provider burn quota faster than feed readers, and most waste is invisible because the script looks
"successful". Audit before tuning:

1. **Compute requests/day = (86400 / interval) × items_per_run**, then read the loop's own log for three counters:
   `already registered/exists` (duplicates), `409` (already done), `429` (rate-limited). Those three numbers are the waste
   budget; anything else is speculation. Example shape: 15 targets × 91 items every 45 min ≈ 43k POST/day, of which a
   tenth were duplicates and a tenth were 429s. `scripts/hitung_api.py LOG.jsonl` prints that table (sends / already /
   429 / other-failed per target plus the share that is recoverable) for any JSONL loop log.
2. **"Already exists" is SUCCESS, not failure.** If the success predicate only accepts 200/201, a `409 already registered`
   is retried every pass forever — same payload, same rejection, thousands of times a day. Match the provider's
   already-done wording first, before the HTTP status check.
3. **Per-item state, not per-target state.** Remember `(target, item)` pairs that were accepted; a flag that only records
   "this target was touched" re-sends all items on the next pass.
4. **Cooldown per target after 429**, sized to the provider's window (hours, not minutes), persisted to a small JSON file
   and consulted before sending. Without it the sweep keeps hammering the one door that is already closed and starves the
   ones that would accept.
5. **Skip targets that are complete.** If a target already holds every item, it must cost zero requests. Print
   `cooldown`/`done` in the run summary so the operator sees why a target was skipped instead of assuming it failed.
6. **Verify "everything is registered" by reading the provider's live list**, never from your own state file. Local state
   keyed by item basename happily reports 91/91 while the provider has zero entries for the new host/account.
7. **Slow the sweep before widening it.** Raising interval 45 min → 3 h cut ~75% of calls with no loss of coverage; adding
   a second account to beat a daily limit usually violates the provider's terms and does not help when the limit is per
   identity/wallet.

