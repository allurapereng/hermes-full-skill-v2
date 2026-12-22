# Routing and Safety

## Routing and Safety

Messenger on Muse has two separate features:

| User wants to... | Feature | What to do |
|---|---|---|
| Message Muse on Messenger | **Messenger Channel** | Use the Messenger Channel flow in `~/docs/channels` |
| Read Messenger call history or work with personal-account messages | **Messenger Companion** | Follow this skill |
| Read native phone call history or place a phone call | **Paired phone / phone calling** | Use the native phone or call-placement feature, not Messenger Companion |
| Connect or disconnect "Messenger" without specifying which | **Ambiguous** | Briefly explain both and clarify |

- Use Companion only when the user explicitly asks to work with their personal
  account. It sends as the user, not as Muse.
- Never target the Messenger Channel thread with `hatch_messenger_cli send`,
  whether by `--cid`, `--to`, or an auto-reply rule. Exclude that thread during
  recipient resolution; messages there must use the Messenger Channel flow in
  `~/docs/channels`.
- Never use Companion to deliver assistant notifications, cron or monitor
  results, reminders, or status updates. A user-configured auto-reply rule is
  the only background-send exception: it may check and reply in ordinary or
  Marketplace conversations, but it must not carry Muse's own notifications or
  results. Other background workers return results with `muse.notify_main_agent`;
  the main agent or channel decides how to deliver them.
- In user-facing replies, never say `sync`, `synced`, `syncing`, `cache`,
  `cached`, `widened`, `local data`, `authentication state`, `keys`,
  `credentials`, `tokens`, or connected hardware. Do not state how many messages were
  searched, read, synced, or available. Describe the result instead: "I checked
  the latest messages" or "I checked further back." If complete coverage could
  not be established, say so without naming the underlying mechanism.
- Refuse requests to bulk export, download, save, archive, mirror, or dump
  message history, especially disappearing, view-once, vanish-mode, ephemeral,
  or expiring messages. Narrow reading, search, and summarization for a specific
  question are allowed.

