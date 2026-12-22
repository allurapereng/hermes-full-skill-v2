# Resuming a paused engagement (recover state BEFORE writing anything)

## Resuming a paused engagement (recover state BEFORE writing anything)

When the user says *"continue the X audit"* / *"lanjutkan audit yang tertunda"* on a target that
already has a workspace, do not start from the workspace alone. The workspace shows what was
**tested**; the mailbox shows what was **committed to and answered**. Recover both, in this order:

1. **Inventory the workspace.** `<BB_DATA>/_progress/<target>*/` — reports, session logs, logs/,
   scripts, creds. Read the session log and the newest report first; they carry the honest
   "outcome" and any cleanup/state residue.
2. **Rebuild the correspondence state from the mailbox** (read-only, `[Gmail]/Semua Email`,
   `TEXT "<vendor-domain>"`). Dump the bodies of the ~5 newest in the thread and answer, explicitly:
   was the report actually SENT (is there a sent copy)? did the vendor reply, and to what? which
   items did they already accept/fix? is a finder's fee or reward pending/paid? is there an open
   promise you made ("I'll do another pass")? That last one is usually THE pending task, and it is
   invisible in the workspace.
3. **Re-verify the findings LIVE before writing.** Note the build fingerprint in the old report and
   check whether it still holds — vendors redeploy between sessions (chunk hashes, server-action ids,
   and the arithmetic of public tools can all change). Re-running the read-only probe is cheap and it
   is what makes "confirmed still live on <date>" honest. Public/unauthenticated surface is the
   cheapest to re-verify and the most likely to have been missed by the account-based sweep.
4. **Then** generate the deliverable and exactly one in-thread draft (see above), threading on the
   captured Message-ID chain so it lands inside the existing conversation rather than as a new one.

Capture the Message-IDs you will thread on in step 2 and reuse them in step 4 — do not re-search for
them at send time.



