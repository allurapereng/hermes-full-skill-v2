# Read Threads and Messages

## Read Threads and Messages

List or resolve threads before reading one:

```sh
hatch_messenger_cli threads --limit 20
hatch_messenger_cli threads --search "Bao" --limit 10
hatch_messenger_cli messages --cid '<CONVERSATION_ID>' --limit 20
```

`threads --search` matches names and nicknames. If exactly one thread matches,
read it; otherwise ask the user to disambiguate. Folder filtering applies only
to `threads`, not `sync`:

```sh
hatch_messenger_cli threads --folder mplace --limit 20
hatch_messenger_cli threads --folder mplace --unread
```

For older retained rows, use `messages --before <TIMESTAMP_MS>`. For unread
catch-up, read `threads --unread`, then the chosen thread with
`messages --after <read_timestamp>`.

If a row says `(decrypt failed)` or `(no thread key)`, treat only that row as
unreadable. Run `repair` and read the thread again before drawing a conclusion;
see Repair Unreadable Messages.

### Return URLs from messages

When asked for a URL from a message, inspect both its text and message-level URL
metadata. Return the relevant value verbatim, preserving scheme, hostname,
port, path, query, fragment, casing, and percent-encoding. Do not normalize,
shorten, decode/re-encode, or rebuild it from a preview. Do not open it unless
the user asks.

### Count total messages

1. Run `threads` and compare the returned list with
   `_cache.cached_thread_count`; if needed, rerun with that count as `--limit`.
2. Deduplicate threads by `conversation_id`.
3. For each thread, run `messages --cid '<CONVERSATION_ID>' --limit 1` and read
   `_cache.cached_message_count`.
4. Sum those counts, not the one-row `messages` arrays.

Sync first for a current or complete count. Qualify an incomplete total using
the user-facing wording above, and never expose the IDs used in the calculation.

### Link to a specific conversation

Only create a deep link when the user asks. Resolve the exact thread and inspect
both `conversation_id` and `is_e2ee`:

- Open one-to-one: `is_e2ee: false` and
  `cid.c.<VIEWER_FBID>:<CONTACT_FBID>`. Compare both values with
  `_cache.self_user_id` and use the other value:
  `https://www.messenger.com/t/<CONTACT_FBID>`.
- Open group: `is_e2ee: false` and `cid.g.<GROUP_ID>`:
  `https://www.messenger.com/t/<GROUP_ID>`.
- E2EE chat: `is_e2ee: true` and `cid.g.<THREAD_ID>`:
  `https://www.messenger.com/e2ee/t/<THREAD_ID>`.

Groups and E2EE chats share the `cid.g.` prefix, so never infer encryption from
the ID prefix, thread type, or name. If `is_e2ee` is absent, sync and resolve
again. For an open one-to-one, do not build the link unless
`_cache.self_user_id` identifies the other participant unambiguously. Use only
the documented numeric portion; never substitute another field, guess, or put
the `cid.c.`/`cid.g.` namespace in the URL. Return a descriptive Markdown link
without separately showing the ID.

