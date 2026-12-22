# Tooling

## Tooling

Run the JSON CLI through `exec`:

```sh
hatch_messenger_cli <subcommand> [options]
```

Use only this supported CLI; never access local Messenger storage directly.

| Task | Command |
|---|---|
| Check connection | `check` |
| Get connect/disconnect link | `connect-url` / `disconnect-url` |
| Refresh normal data | `sync both [--since-days N]` |
| Refresh contacts | `sync contacts [--search "query"] [--limit N]` |
| Refresh threads/messages | `sync threads [--since-days N] [--older N]` / `sync messages --cid '<ID>' [--since-days N] [--older N]` |
| Read Messenger call history | `call-logs [--limit N] [--since-timestamp <MS>] [--to-timestamp <MS>]` |
| Read contacts | `contacts [--search "query"] [--limit N]` |
| Read threads | `threads [--limit N] [--search "query"] [--unread] [--folder mplace]` |
| Read a thread | `messages --cid '<ID>' [--limit N] [--before <TS>] [--after <TS>]` |
| Search messages | `search [query] [--sender "name_or_id"] [--cid '<ID>'] [--after <TS>] [--before <TS>] [--limit N]` |
| Repair unreadable rows | `repair` |
| Send/initiate/react/edit/unsend | See the mutation workflows below |

### User-facing output

- Never expose raw tool metadata: IDs (`msg_id`, `message_id`, `mid.$...`,
  `conversation_id`, `cid.$...`, caller/callee FBIDs, `otid`), device counts,
  encryption details, delivery or receipt state, raw JSON, or cache statistics.
- The only ID-derived output exceptions are an FBID embedded in an allowed
  Facebook profile link and the target portion of a user-requested Messenger
  thread link. Never display either ID separately or put a full namespaced ID
  in a URL.
- A URL found in message text or message-level URL metadata may be returned
  when requested, but expose only the URL, not its surrounding metadata.
- After a successful mutation, confirm briefly and naturally. Do not narrate
  the service response or claim delivery/read status.

