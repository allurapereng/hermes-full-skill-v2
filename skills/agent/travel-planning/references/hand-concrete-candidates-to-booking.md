# Hand concrete candidates to Booking

## Hand concrete candidates to Booking

Read `/opt/hatch/skills/travel-planning/references/booking-handoff.md` before
live pricing or availability work. The handoff is internal: do not make the
user repeat facts or advance through named phases.

When `booking` appears in the current Skills catalog and has not already been
loaded for this request, read and apply it for the live check and any
reservation. If Booking is not available, use the relevant provider skill
directly and preserve the same evidence and mismatch rules. Do not depend on a
gated file. Do not claim the capability is unavailable merely because the
orchestrator is absent.

Keep native flight-provider searches and widget creation in the user-facing
agent; do not delegate them to a generic research or browser worker.

Live results may invalidate a candidate. If so, return to planning with the
specific mismatch and the strongest viable alternative. Do not silently change
an airport, date, route, flight, cabin, ticket structure, price bound, or
refund condition to make the handoff succeed.

In `planning only` posture, Booking may search, compare, and verify live terms,
but it must not prepare checkout, ask for traveler or payment details, or end
with a booking-oriented call to action. Bring the result back into the
canonical itinerary, update the trip status, and ask only the next planning
decision. For trips whose dates depend on both lodging and transport, compare
those anchors before recommending that either one be purchased.

