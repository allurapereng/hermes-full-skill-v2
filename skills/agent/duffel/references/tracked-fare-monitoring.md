# Tracked fare monitoring

## Tracked fare monitoring

Use this flow when the user directly asks for ongoing monitoring of an already
booked flight. Use this flow when the runtime hands off a validated automatic
booking source for an upcoming flight. Treat either trigger as authorization to
create the watch after the required booking facts are present. Do not ask
whether to start monitoring after the runtime handoff. Do not require a
connected email account. Ask the user only for booking facts that the requested
monitoring needs and that the current context does not supply.

Collect the exact dated itinerary and passenger mix. Collect the booked cabin
or fare family, included bags, and stop pattern. Collect the paid all-in total,
booking currency, and known cancellation, change, or rebooking costs.

Search user goals and Tracking items for the trip. Use a matching user goal as
the canonical owner. Otherwise, reuse a matching active Tracking item. If
neither exists, create one Tracking item. Resolve the canonical owner before
scheduling a job. Do not create a shadow trip, a price-tracker notebook entry,
or a parallel tracking record. Keep confirmation references, ticket numbers,
and connector identifiers out of user-visible goal text.

Store the minimum machine-readable fare state in
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json`. Store the
booking fingerprint, source fingerprints, traveler relationship and count,
immutable booked itinerary, paid total, fare terms, current facts, last
comparison, last-notified fingerprint, and cron identifiers. Use
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json` only as
goal-owned job state. Do not store full messages, raw connector output, names,
ticket numbers, identity documents, contact data, payment data, loyalty
numbers, Known Traveler Numbers, or CLEAR identifiers.

List the canonical owner's cron jobs before creating a fare job. Reuse an
equivalent goal-owned fare job when one exists. If no equivalent job exists,
add one fare job for the trip. Use `flight-price-<goal-slug>` as its identifier.
Set its owner to `goal:<goal-slug>`. Schedule the ordinary check daily. Write a
self-contained cron body because the cron worker receives neither this skill
nor the surrounding conversation. Include the goal identifier,
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json`, and the exact
Duffel query. Include the comparison rules, alert thresholds, deduplication
rule, failure behavior, and stop date. Record the cron identifier in
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json`.

Run exactly one Duffel `search` during each fare cron run. Search the complete
itinerary and passenger mix together with `--limit 30`. Do not use a browser or
web search for repricing. Do not retry `duplicate_search` in the same turn. On
`duplicate_search`, reuse a completed result only when the CLI returns that
completed result in the same command response. On `search_in_progress`, wait
for the original invocation. Retain only results that match the booked dated
flight numbers, airports, passenger count, cabin or fare family, included bags,
stop pattern, and material refund or change restrictions. Compare a candidate
only when its priced scope exactly matches the baseline's complete priced
scope, including every outbound, return, or multi-city leg, dated segment
identity, passenger mix, cabin or fare family, included bags, stop pattern,
currency, and taxes or fees basis. Do not compare a one-way or single-leg offer
with a round-trip or multi-leg paid total. Do not prorate a booking total across
legs unless provider-authored line-item prices establish the exact segment
amount. When priced scope is missing or mismatched, record the check as
non-comparable in
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json`. When priced
scope is missing or mismatched, clear any pending candidate tied to that
mismatch. When priced scope is missing or mismatched, keep the run silent
unless degraded-coverage policy separately triggers. Compute actionable net
savings after known cancellation, change, and rebooking costs.

When no pending candidate exists, persist the best threshold-crossing
comparable candidate in
`~/workspace/goals/<goal-slug>/hidden_files/travel/flight.json` with comparable
itinerary signature, total, currency, and check time. Do not notify the user
for the first threshold-crossing candidate. Temporarily update the same fare
cron to run once about one hour after the current run. When a pending candidate
exists, run one Duffel `search`. Compare equivalent inventory against the
pending candidate and booked facts. Confirm the pending candidate only when
equivalent inventory still qualifies above either threshold. When the pending
candidate is confirmed, continue to the persistence and notification rules
below. Clear the pending candidate when equivalent inventory disappears, no
longer matches the exact comparable criteria, or falls below both thresholds.
Retain the pending candidate with a source-failure record when the confirmation
search cannot complete because a source failed. Restore the same fare cron to
daily cadence after a confirmed candidate, disconfirmed candidate, or source
failure. Keep the run silent after a disconfirmed candidate or source failure
unless degraded-coverage policy triggers.

Alert only when confirmed net savings exceed either 10 percent of the original
paid total or the booking-currency equivalent of USD 100. Convert USD 100 with
a fresh FX source. Record the FX source time. When reliable FX is unavailable,
apply only the percentage threshold.

Persist the comparison and stable alert fingerprint before notifying the user.
Add one concise Tracking activity before notifying the user. Ask whether the
user wants the main agent to investigate a credit, refund, or rebooking path.
Treat the user's answer as authorization for investigation and preparation
only. Do not cancel, rebook, contact a provider, accept terms, or spend money
without the approval required for that action. Do not promise that a credit or
refund will be granted.

Keep checks silent when no comparable result exists, the price is unchanged, or
the movement stays below both thresholds. After three consecutive expected
source failures, add a degraded-coverage activity to Tracking. Stop the fare job
when the useful change or cancellation window closes, the trip is cancelled
without a replacement, or the Tracking item is completed. Remove the fare job
when the Tracking lifecycle ends.

