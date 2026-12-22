# Edit or Unsend an Existing Message

## Edit or Unsend an Existing Message

Messenger does not support unsending messages from Marketplace conversations.
If an unsend target belongs to Marketplace, stop before preview or approval,
do not call `hatch_messenger_cli unsend`, and tell the user plainly that the
message cannot be unsent from a Marketplace conversation.

For supported non-Marketplace conversations, both operations work in open and
E2EE threads. `--cid` is optional for both edit and unsend: the wrapper forwards
it when provided and otherwise leaves conversation inference and validation to
the vendored CLI. Apply this shared workflow:

1. Resolve the exact target from `messages` or `search`; never guess its ID.
   Only operate on a message whose `sender_id` matches `_cache.self_user_id`.
2. If an older target is missing, deep-fetch that thread with
   `sync messages --cid '<CONVERSATION_ID>' --older 200` or
   `--since-days N` (up to 30), then resolve it again.
3. Immediately before the preview, run `sync messages --cid '<CONVERSATION_ID>'`
   and read the target again. If it changed or is ambiguous, refresh the preview.
4. Show **Thread:** only when `thread_type` is `GROUP` or
   `SECURE_MESSAGE_OVER_WA_GROUP`, plus the original **Timestamp:** in the
   user's local timezone. Never show the sender, a raw ID, or a millisecond
   timestamp.
5. Wait for explicit confirmation immediately before executing. Single-quote
   `--mid` and `--cid` when provided so the shell cannot expand `$` sequences.
6. Call the mutation at most once per target per user request. Do not retry a
   failure or trigger approval again; report the returned reason once and stop.

### Unsend

Unsend removes the user's message for everyone. The preview also includes
**Message:** with the exact current text as a Markdown blockquote.

```sh
hatch_messenger_cli unsend [--cid '<CONVERSATION_ID>'] --mid '<MESSAGE_ID>'
```

Only unsend when the user explicitly asks to unsend, delete, take back, or
remove their own message. Do not treat an initial `not found` as final until the
deep-fetch step above has been attempted.

### Edit

Edit only when the user explicitly asks to edit, fix, or reword one of their
own text messages. The preview also includes **Before:** with the current text
and **After:** with the exact replacement, each as a Markdown blockquote. If
the requested replacement changes, preview again.

```sh
hatch_messenger_cli edit [--cid '<CONVERSATION_ID>'] --mid '<MESSAGE_ID>' --text-stdin << 'HATCH_MSG'
replacement text
HATCH_MSG
```

The replacement must exactly match the confirmed Message Text Input body.
Recipients see an "edited" marker immediately; editing does not generate a
notification or unread bolding.
Messenger typically limits edits to about 15 minutes after sending and about
five edits per message; stale, over-limit, and non-text edits fail.

