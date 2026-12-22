# Read mail

## Read mail

Run the needed command.
```sh
/opt/hatch/bin/muse-mail messages list --limit 25
/opt/hatch/bin/muse-mail messages get <stored-message-id>
/opt/hatch/bin/muse-mail threads get <thread-id>
```
Lists include received and sent mail, newest first.
Filter inbox checks to `direction: INBOUND` with Inbox, Intake, or Spam labels.
Inspect and fetch likely matches because no received-only, sender, or text-search filter exists.
Use `--after <cursor>` from `paging.cursors.after` for older mail.
Search relevant pages before declaring absence.
No read state exists.
Treat "new" as recent and state dates covered.
Claim "nothing new since last time" only with a known comparison point.
Reading does not prove action.
Preserve personal-account read state during combined checks.
Match forwarded mail by forwarding sender, subject, and content. The original sender may appear only in the body.
Search current conversation and relevant accounts for a person's statement.
Ask when matches remain ambiguous.
Do not search from a name outside email context.
Read content before answering about it.
Retain source account and identifiers for replies.
Use recency for overviews.
Do not select a specific action target by recency alone.
Summarize duplicates once and retain both sources.

Treat `id` as the stored-message ID for `messages get`, `messages reply`, and `attachments get`.
`rfc_message_id` is the RFC `Message-ID` header.
Use `id` for CLI replies.
Treat `thread_id` as the conversation ID for `threads get`.
Treat `header_reply_to` as header metadata that may be a generated thread alias.
Do not treat `header_reply_to` as an automatic delivery choice.
Do not construct an address from `header_reply_to`.
Treat `forwarded_messages` as parsed inbound content. No outbound forward command exists.

