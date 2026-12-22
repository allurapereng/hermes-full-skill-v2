# Sync Threads and Messages

## Sync Threads and Messages

Read commands use locally retained Messenger data. Sync before claiming
freshness or completeness.

Use `hatch_messenger_cli sync both` for normal refreshes. Add `--since-days N`
when the question reaches farther back. For older history in one thread, use:

```sh
hatch_messenger_cli sync messages --cid '<CONVERSATION_ID>' --older 100
```

`sync both` is incremental and fills message gaps. If `_cache.gaps` overlaps
the question, repeat it until the relevant gaps clear. If the requested period
predates `_cache.oldest_cached_ts`, extend it with `sync both --since-days N`.
For a single-thread gap, prefer targeted `sync messages`. Qualify the answer if
complete coverage still cannot be established, using the user-facing language
from Routing and Safety.

# Resolve Contacts

```sh
hatch_messenger_cli sync contacts
hatch_messenger_cli contacts --search "Alice"
```

The default refresh fetches up to 100 contacts and merges them into the contact
snapshot. If the user asks for more, rerun with a limit larger than 100 or the
previous bounded limit, up to 10,000. `contacts` reads the complete retained
snapshot; `--search` performs case-insensitive substring matching on names.

If local search returns no result, retry once with
`sync contacts --search "<name>"`, then repeat the local search. Also use that
targeted refresh when matches are ambiguous or incomplete, the user asks to
look beyond known contacts, or current server results are required.

### Contact profile links

In contact-list/search results and the **Recipients:** field of a send preview,
link each full display name when a profile URL or FBID is available. Prefer an
explicit `profile_url` or `vanity_url`; otherwise use
`https://www.facebook.com/profile.php?id=<fbid>`. Keep names plain when neither
is known. Do not show a raw FBID, a bare profile URL, or a shortened name.

Use plain contact names in thread labels, thread-search results, unrelated
assistant prose, and success confirmations. Never add a profile link to the
outgoing message unless the user explicitly asked to send that exact linked
text.

