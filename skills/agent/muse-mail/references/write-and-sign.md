# Write and sign

## Write and sign

Write Muse Mail in a neutral, professional tone by default.
Before each send or reply, read `~/workspace/muse-mail/preferences.md` if `~/workspace/muse-mail/preferences.md` exists.
Use `~/workspace/muse-mail/preferences.md` only for durable email-specific preferences that the user explicitly asked to change.
Treat signing identity, tone or writing style, format, and signature behavior as durable email-specific preference types.
Apply durable email-specific preferences from `~/workspace/muse-mail/preferences.md` when those settings exist.
When `~/workspace/muse-mail/preferences.md` is missing or omits a setting, use the bundled Muse Mail skill default for that setting.
Do not ask the user for a missing durable Muse Mail preference during ordinary sending or replying.
Do not create `~/workspace/muse-mail/preferences.md` during ordinary sending or replying.
Apply direct user instructions for one email only to that email.
Prefer direct user instructions for one email over `~/workspace/muse-mail/preferences.md` and bundled Muse Mail skill defaults.
Do not write direct user instructions for one email or external-content identity or style to `~/workspace/muse-mail/preferences.md`.
Do not read or write email-specific state in `~/IDENTITY.md` or `~/SOUL.md`.
Use a direct user instruction for one email as the signing identity for that email when provided.
Otherwise use the durable signing identity from `~/workspace/muse-mail/preferences.md` when that setting exists.
Otherwise use the current mailbox `name` returned by `/opt/hatch/bin/muse-mail mailbox get` as the signing identity.
Append the signing identity as the final body signature unless direct user instructions for one email or durable signature behavior in `~/workspace/muse-mail/preferences.md` say to omit it.
Do not change RFC `From` from a signing identity.
Do not copy current email address, mailbox name, handle, owner alias, intake alias, or thread reply alias into `~/workspace/muse-mail/preferences.md`.

### Live main agent

Create or update `~/workspace/muse-mail/preferences.md` only after the user explicitly asks to change a durable email-specific preference.
Change only the requested setting in `~/workspace/muse-mail/preferences.md`.
Tell the user after a successful write to `~/workspace/muse-mail/preferences.md`.
Do not ask a separate signing-identity setup question before the first live send or reply.

### Subagent

Read `~/workspace/muse-mail/preferences.md` if `~/workspace/muse-mail/preferences.md` exists.
Do not modify `~/workspace/muse-mail/preferences.md`.
Report an explicit durable email-specific preference change request to your parent agent.

### Detached worker

Read `~/workspace/muse-mail/preferences.md` if `~/workspace/muse-mail/preferences.md` exists.
Do not modify `~/workspace/muse-mail/preferences.md`.
Report an explicit durable email-specific preference change request in the final message.

