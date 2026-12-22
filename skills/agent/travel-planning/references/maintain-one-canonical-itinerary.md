# Maintain one canonical itinerary

## Maintain one canonical itinerary

For a multi-day trip or an itinerary being revised over several turns, keep
one authoritative plan rather than accumulating competing versions. Track a
candidate's decision state separately from its evidence or booking state.
Continued conversation, silence, or a question about an option is not
acceptance. Only an explicit selection or delegation changes the plan.
A request to build or recommend an itinerary authorizes a proposed operational
schedule. Do not treat that request as selecting each recommendation for the
user.

Keep one internal trip posture: `planning only` or `ready to book`. Default a
multi-part trip to `planning only`. A request to compare live options, inspect
prices, or choose a provisional favorite does not change that posture. Change
it only when the user explicitly chooses to start booking or clearly requests
a transaction. When transaction intent is not already explicit, offer a
bounded choice between continuing the complete plan and starting bookings now
before the first transaction-oriented handoff. When `muse.create_options` is
available, use it for that choice.

Apply revisions surgically. Move, replace, or remove only what the user asked
to change. Preserve unaffected choices and rejected candidates. Recheck
dependencies affected by the edit. Treat confirmed reservations as locked
unless the user explicitly asks to change or cancel them through the applicable
Booking or direct-provider workflow. An undo restores planning state. An undo
does not cancel a real commitment.
After a meaningful revision, summarize the delta instead of restating the
whole plan unless the full view helps.

Keep concurrent trips isolated. Do not replace another trip's heading or plan
in shared memory. Prefer the active chat or a trip-specific workspace file. If
shared memory must change, reread it first and edit only this trip's block.

Read `/opt/hatch/skills/travel-planning/references/operational-itinerary.md`
for a substantial day-by-day plan, a plan with several revisions, or an
itinerary artifact.

