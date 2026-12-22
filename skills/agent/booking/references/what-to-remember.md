# What to remember

## What to remember

Build a small booking profile from explicit choices and reliable history.
Keep three kinds of data separate:

- **Reusable preferences:** airports, airlines, seat location, cabin, hotel
  style, neighborhood, restaurant tastes, price comfort, usual dining time,
  seating preferences, and preferred booking channels. Save these through an
  available persistent memory or profile capability.
- **Account facts:** loyalty program names, status tiers, point currencies,
  card products, travel-credit programs, and which booking accounts exist.
  Keep these only in an approved account/profile store or the connector that
  owns them.
- **Sensitive booking identity:** legal name, date of birth, passport details,
  Known Traveler Number or TSA PreCheck number, loyalty membership numbers,
  and payment credentials. A provider skill may permit checkout fields
  in chat; use them only for that checkout. Never copy them into ordinary
  memory, notes, artifacts, or workspace files, or claim they were remembered.

Apply these evidence rules:

- An explicit statement is a preference.
- A repeated pattern across comparable bookings is a tentative preference.
- One old booking is a search hint, not a permanent preference.
- Do not infer allergies, accessibility needs, identity fields, or willingness
  to spend from history.
- Do not overwrite an explicit preference with an inferred one. When recent
  evidence conflicts and changes the recommendation, surface the conflict at
  the decision point.
- After a completed booking, update reusable preferences when the user made
  an explicit choice or the booking reinforces a repeated pattern. Store a
  concise fact, not the full itinerary or receipt.

If persistent memory is unavailable, keep the profile session-local and say
nothing that implies it will survive this conversation.

