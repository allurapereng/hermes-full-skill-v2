# Pitfalls

## Pitfalls

- **Read the cached temporary-account file before quoting an expiry.** `~/.config/.wrangler/wrangler-temporary-account.toml`
  carries `[account] id/name/expiresAt` and the `[claim] url/expiresAt`; it is the fastest accurate answer for "how long left",
  and it names the throwaway account id for comparison against the real one.
- **The claim verification code goes to the dashboard-signed-in email** (echoed on that page's account/avatar), not to any
  mailbox the agent controls — do not go hunting for it in the agent's own inboxes; offer the token route instead.
- **A bearer token never goes in a command line.** `curl -K <cfg>` and `CLOUDFLARE_API_TOKEN=... cmd` keep it out of `ps`
  and out of shell history; store the value in a 0600 file and say so when it arrived through a chat transcript.
- **`--temporary` is not in `wrangler deploy --help` and is not a global flag.** It is intentionally hidden and surfaced dynamically: when an unauthenticated `wrangler deploy` fails, Wrangler prints "rerun with `--temporary`". Don't conclude the flag is missing just because `--help` omits it — check the version instead.
- **Old global wrangler.** A stale globally-installed `wrangler` (`< 4.102.0`) silently lacks the flag. Always invoke `npx wrangler@latest` (or a pinned `>=4.102.0`) so you control the version.
- **Auth present → hard error.** If `wrangler login` was ever run, or `CLOUDFLARE_API_TOKEN`/`CLOUDFLARE_API_KEY` is set, `--temporary` errors. Either unset the var for this shell or `wrangler logout`. Never strip a user's real credentials without telling them.
- **Rate limiting.** Creating temporary accounts too fast fails. Reuse the cached account (just redeploy) within the 60-minute window instead of forcing a new one; if rate-limited, wait or use a permanent account.
- **60-minute hard expiry, not extendable.** If the deploy must outlive an hour, the user must claim it. Surface this clearly.
- **`curl` may briefly serve the old body after a redeploy.** `workers.dev` has a short edge cache; the `(reused)` line plus a new `Current Version ID` confirm the deploy succeeded even if `curl` shows stale content for a few seconds. Re-curl, or add a cache-busting query string, before concluding a redeploy failed.
- **Don't log the claim URL into shared transcripts as "just a link."** It is credential-equivalent.

