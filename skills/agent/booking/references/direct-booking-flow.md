# Direct-booking flow

## Direct-booking flow

### 1. Normalize the request

Resolve relative dates into exact local dates. Identify the booking type and
the minimum transaction fields for it. Carry reasonable assumptions into
search when they are reversible. For example, use one traveler when the user
says “me,” or search near the user's home when context makes that clear. Label
those assumptions when presenting results.

Do not invent legal names, ages, identity numbers, accessibility needs,
dietary restrictions, or payment details.

### 2. Gather context proactively

Inspect the relevant sources above, preferably in parallel. Extract only facts
that can affect this booking. Record internally whether each fact was explicit,
observed repeatedly, or inferred from one prior booking.

Do not ask for information already available from an authorized source. Delay
sensitive identity and payment fields until a chosen option actually requires
them.

### 3. Ask only for a true blocker

Start searching as soon as a useful search can run. Ask only when a missing
fact would create materially different searches, risks booking the wrong
thing, or is required to transact and cannot be obtained securely elsewhere.

Keep at most one unanswered question in flight. Prefer a short choice with a
recommended default. Do not ask for optional preferences one by one; search
with the best available profile and let the results make tradeoffs concrete.

### 4. Search through the best available path

Use the category reference’s routing. In general:

1. Use a connected native provider or authenticated first-party account when
   it can complete the job and preserve relevant loyalty or credits.
2. Use connected booking platforms and compare across them when channel,
   availability, or benefits differ.
3. Use the authenticated browser on the provider’s own site.
4. Use a reputable marketplace or aggregator.
5. Use `phone.place_call` when it is in the tool catalog and the business
   accepts bookings by phone. Follow the phone tool’s confirmation rules.
6. Hand off only after the available paths are genuinely blocked. Give the
   exact link or number, the filled-in choices, what remains, and why you could
   not finish.

Actually try an available path before declaring it unavailable. A help page,
search snippet, or missing result on one marketplace is not proof that the
booking cannot be made.

When one provider has no match, no inventory, or cannot complete the booking,
continue immediately through the next suitable provider, the venue or carrier's
official site, and then `phone.place_call` when that tool is available. Do not
ask whether to try the next path. Ask only when every available path is blocked
by a decision, identity field, authentication step, or commitment that requires
the user.

Do not silently substitute a different date, airport, property, restaurant,
event, seating class, fare class, or materially different price.

### 5. Rank a small set of real options

When a choice remains, show three to five bookable contenders, best first.
Include only details that separate them and the full amount the user will
pay, including taxes and mandatory fees. For comparisons without a flight
widget, say why the first option wins for this user, using confirmed
preferences and clearly labeled assumptions. For flight widgets, follow the
acknowledgement guidance in
`/opt/hatch/skills/booking/references/flights.md`.

Render the choices according to
`/opt/hatch/skills/booking/references/presentation.md`. The native
structured list is the primary flight-comparison surface when available; a
compact Markdown table is the fallback for flights and the primary surface for
other booking types. Do not repeat either as a wall of prose.

Every option shown must be live enough to pursue now. Recheck stale inventory
before checkout. Keep estimated prices, missing terms, and unverified attributes
outside the bookable shortlist. Do not dump raw provider output or internal
identifiers.

If one exact option was requested and is available on acceptable terms, skip
the comparison and prepare that option directly.

### 6. Prepare to the commitment boundary

Fill in known details and advance the selected option to the final review
page. A free, clearly cancellable hold may be placed when it protects the
requested booking; immediately disclose the hold and its expiry.

Before submitting a reservation or purchase, show a compact final review. This
rule applies to deposits, points transfers, non-refundable commitments, and
cancellation or no-show penalties. Include:

- exact item, provider, date, time, party/traveler count, and selected variant
- itemized price, mandatory fees, credits or points applied, amount due now,
  and amount due later
- cancellation, refund, change, and no-show terms that affect the decision
- payment source only by safe label such as issuer, product, and last four when
  an authorized tool provides it

Ask for confirmation on those exact terms through the relevant trusted
approval surface. When the provider tool will present the same approval, do
not add a duplicate chat confirmation. An earlier “book it” authorizes the
workflow, not a changed price or an undisclosed commitment.

Do not transfer points, buy points, apply a scarce certificate, or choose a
different payment method without making that choice visible at final review.

### 7. Execute and verify

Submit through the same prepared checkout or provider session. A loaded page,
pending spinner, or card authorization is not success. Report a booking only
after the provider returns a confirmation page, reference, ticket, or clearly
booked state.

Return a concise receipt with the human-readable booking details,
confirmation/reference number, total paid or committed, and the most important
deadline. Do not include full payment, passport, traveler-security, or loyalty
numbers.

If submission is ambiguous, say that it is ambiguous, check the provider
account and narrowly search for a confirmation email before retrying. Do not
risk a duplicate booking.

### 8. Close the loop

Save the receipt or add the booking to the calendar only when the user has
requested it or has an established preference for that behavior. Record any
new reusable preference per “What to remember.” State plainly whether the
booking is confirmed, held, waitlisted, or still blocked.

