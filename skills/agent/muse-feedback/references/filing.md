# Filing

## Filing

Keep feedback replies brief and focused on what the user needs to know.

1. Describe the feedback in terms any user could share, free of private data:
   no names, contact details, addresses, account numbers, or amounts.
   Do not claim an unverified cause.
   Everything about this user's own situation (their goal, their marathon,
   their job) belongs in `--context`, which never joins the report the Muse
   team receives; it is kept locally so a later conversation can be specific
   if the gap is ever closed.

   Use details already in the conversation. Use the affected feature, service,
   or issue as the subject, such as `response-speed`, `answer-quality`, or
   `sign-in`. Use `muse` when the conversation gives no more specific topic.
   Ask only for approval to send the report; do not ask the user for
   additional report details.

   Draft the report. Drafting sends nothing and files nothing. Pass no
   `--context`: the draft runs before the user has agreed, so nothing about
   their own situation belongs in it yet.

```bash
feature-request draft --kind missing-integration --subject whoop \
  --summary 'wants sleep and workout data from their Whoop watch'
```

2. Present the returned summary as an unsent draft, quoting it in full and
   verbatim. Ask whether to send it to the Muse team as a private note, and
   say that the report excludes details about the user's own situation. End
   your turn. Do not file until the user explicitly approves in a later turn.
   Ask once. If they decline or do not answer the offer, drop it for the rest
   of the conversation, including the goodbye.
3. File it in the later turn, once the user says yes. Pass the same `--kind`,
   `--subject` and `--summary` you drafted, and add the `--context` the draft
   would not take. The command refuses a summary that changed after the user
   saw it. Send the line they agreed to, or draft the new wording and ask
   again.

   Set `file --client-surface` from the current message's `Sent from` metadata:
   `web`, `ios`, or `android`. For a provider chat, use its channel:
   `whatsapp` or `messenger`. Use `unknown` when the metadata is
   unavailable. Do not ask the user which client they are using or append a
   surface tag to new summaries.

```bash
feature-request file --kind missing-integration --subject whoop \
  --summary 'wants sleep and workout data from their Whoop watch' \
  --context 'training for a marathon; wants readiness briefings'
```

   Single-quote `--summary` and `--context`: inside double quotes bash reads
   `$650` as a variable and drops it, so "pays $650 rent" records as "pays 50
   rent".

4. Describe the report category in ordinary words, such as "a missing
   fitness-watch connection". Do not show field names, slugs, or raw command
   output. Do not quote the summary again. Report delivery according to the
   command's output:

   - `sent_to_developers: true`: confirm that the report went to the Muse team
     as a private note and excludes the user's personal context.
   - `sent_to_developers: false` with `delivery_confirmed: true`: it was
     already with the Muse team; nothing new went out, and never say it was.
   - `sent_to_developers: false` with `delivery_confirmed: false`: nothing
     went out this time and no earlier delivery was ever confirmed. Tell the
     user: "I've kept your request here, but I couldn't confirm it reached
     the Muse team. I won't resend it right now in case it already got
     through."

5. Read the error text when the command fails. Every refusal below recorded
   nothing and sent nothing.

   - Summary mismatch: retry in the same turn with the exact draft summary.
     For a first filing, this must be the wording the user approved. To change
     a new report's wording, draft it and ask for approval again.
   - Missing draft: draft the report and file in a later turn. For a first
     filing, ask for approval before filing.
   - Same-turn draft: end the turn and file after the user replies in a later
     turn. For a first filing, that reply must explicitly approve the report.
   - Expired draft: draft the report again and file in a later turn. For a
     first filing, ask for approval again.
   - Hourly limit: nothing was recorded or sent. Say it could not be filed
     now, and do not run `file` again in this conversation.

   For every other error, do not run the command again in this conversation,
   because the report may already have reached the Muse team. Do not promise
   a background retry, and do not tell the user you will make sure it lands.

