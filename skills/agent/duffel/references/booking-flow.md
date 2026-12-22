# Booking flow

## Booking flow

1. Start by searching the complete itinerary and exact passenger mix together.
2. Present the shortlist through
   `/opt/hatch/skills/booking/references/flights.md`.
3. If Travel Planning delegated the search in `planning only` posture, return
   the selected itinerary to Travel Planning and stop. Do not continue into
   seats, traveler details, validation, or checkout until the posture changes
   to `ready to book`.
4. Optionally show `seat-options` and collect bookable seats.
5. Collect required passenger details and any loyalty account the user wants
   attached.
6. Let `/opt/hatch/skills/booking/references/flights.md` choose between the
   native path and the airline website. When it chooses the airline website,
   follow
   `/opt/hatch/skills/booking/references/browser-booking.md`. Recheck the
   itinerary and terms. Do not require the user to complete the checkout.
7. Otherwise continue through the supported native path without asking the
   user to choose an implementation provider. Run `validate-booking` until
   `ready_to_book: true`, select an exact returned Stripe Link payment method,
   and call `book` once with the same offer, booking document, and seats.
8. On success, report every carrier confirmation reference/PNR and ticket
   status. Do not add the Duffel name to the message. Any required provider
   attribution belongs to the provider-controlled approval or receipt surface.

Do not skip validation or silently change the selected offer, route, passenger
mix, fare, or seats before booking.

