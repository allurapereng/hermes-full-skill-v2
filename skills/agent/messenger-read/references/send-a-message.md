# Send a Message

## Send a Message

Send only on an explicit request and never to a guessed recipient.

### Resolve the recipient

1. Use `threads --search` for an existing conversation.
2. A request for a one-to-one, direct, or individual chat is a hard constraint.
   Before using `--cid`, verify `thread_type` is not a group and participant
   metadata contains no one beyond the user and intended recipient. Never fall
   back to a matching group.
3. If there is no verified one-to-one thread, follow the contact workflow. Use
   `--to <FACEBOOK_USER_ID>` only when that exact FBID appears on the intended
   person's current name-based `contacts --search` result. When only an FBID was
   initially available, it must exactly match an unambiguous record from
   unfiltered `contacts`.
4. An ID from thread participants, message metadata, memory, earlier output, or
   user text does not authorize `--to`. If the exact contact cannot be resolved,
   ask for the person's name or explain that the contact cannot be resolved.

### Preview and execute

Immediately before sending, show:

- **Thread:** only for `GROUP` or `SECURE_MESSAGE_OVER_WA_GROUP`;
- **Recipients:** resolved full names, linked according to Contact profile links;
- **Message:** the exact outgoing text as a Markdown blockquote; and
- **Attachment:** when present, followed on its own line by
  `![filename](sandbox://workspace/<workspace-relative-path>)` outside the
  blockquote.

Use names rather than IDs. Wait for explicit confirmation; if the user changes
anything, show the revised preview and wait again. Then call exactly one form:

```sh
hatch_messenger_cli send --cid '<CONVERSATION_ID>' [--attach <FILE>] --text-stdin << 'HATCH_MSG'
message text
HATCH_MSG
```

```sh
hatch_messenger_cli send --to '<FACEBOOK_USER_ID>' [--attach <FILE>] --text-stdin << 'HATCH_MSG'
message text
HATCH_MSG
```

For attachments, use a readable local path. If the source is outside the
workspace, copy it into `~/workspace/` first and use that same copy in both the
preview and `--attach`. Leading `~` resolves to the Muse home directory.

### Automatic replies

The user may create a recurring rule that checks their ordinary or Marketplace
conversations and replies for them. Build it once they have named the
conversations, how often to check, and the exact reply text; ask only for
settings that are genuinely missing.

Before creating the rule, preview the conversations it covers, how often it
checks, and the exact reply text as a Markdown blockquote. Wait for explicit
confirmation, then create it. The rule's individual replies are not previewed
again in chat. When Messenger approvals are on, Muse shows each reply for
approval before it sends.

### Initiate a Marketplace conversation

Use `marketplace initiate` only when the user explicitly asks to contact the
seller of a specific listing. Resolve the listing and its positive numeric ID,
then preview:

- **Listing:** its title or URL, not only its ID; and
- **Message:** the exact text as a Markdown blockquote.

Wait for explicit confirmation, then call once using the Message Text Input
rule:

```sh
hatch_messenger_cli marketplace initiate \
  --listing-id <LISTING_ID> \
  --text-stdin << 'HATCH_MSG'
message text
HATCH_MSG
```

`created: true` means a new thread was created and the message was sent.
`created: false` means the existing buyer/seller thread was returned and no
message was sent. In the latter case, use the returned `conversation_id`
internally to sync and read the thread, then use the normal send preview and
confirmation workflow for a follow-up. Never call `marketplace initiate` again
for that follow-up.

