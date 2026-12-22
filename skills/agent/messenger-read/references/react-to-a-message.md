# React to a Message

## React to a Message

Reactions work in open and E2EE conversations with the same command. The
vendored Messenger CLI chooses the correct transport from the resolved thread.
You may react to either the user's own message or another participant's
message. `--cid` is optional at the wrapper; when omitted, the vendored CLI
owns conversation inference and any target-specific requirement. The vendor
also validates `--emoji`, which must be exactly one emoji. The command adds a
reaction when none exists and changes the user's current reaction when one does.

1. Resolve the exact target from `messages` or `search`; never guess its ID. If
   an older target is missing, deep-fetch that thread with
   `sync messages --cid '<CONVERSATION_ID>' --older 200` or `--since-days N`,
   then resolve it again.
2. Immediately before previewing, run
   `sync messages --cid '<CONVERSATION_ID>'` and read the target again. If it
   changed or is ambiguous, refresh the preview.
3. Show **Thread:** only for a group, **Message:** with the target text when it
   has text, and **Reaction:** with either the exact emoji or “Remove your
   reaction.” Use names, never raw IDs.
4. Wait for explicit confirmation. If the target or reaction changes, preview
   again. Single-quote `--mid`, the emoji, and `--cid` when provided so the
   shell cannot expand `$` sequences or alter the emoji.
5. Call `react` once per requested state. Do not retry a failure or trigger
   approval again; report the returned reason once and stop.

Add or change the user's reaction (exactly one emoji):

```sh
hatch_messenger_cli react --cid '<CONVERSATION_ID>' --mid '<MESSAGE_ID>' --emoji '❤️'
```

Remove the user's current reaction:

```sh
hatch_messenger_cli react --cid '<CONVERSATION_ID>' --mid '<MESSAGE_ID>' --remove
```

`--cid` may be omitted; the wrapper forwards it only when provided and otherwise
leaves inference to the vendored CLI. `--emoji` and `--remove` are mutually
exclusive; use `--emoji` to add or change a reaction and `--remove` to remove
it. Emoji validity is enforced by the vendor. After success, confirm briefly
and naturally without exposing message IDs, transport details, or raw tool output.

