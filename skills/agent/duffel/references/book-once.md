# Book once

## Book once

```sh
stripe-link payment-methods list --format json

duffel book --offer-id off_… --payment-method-id pm_… \
  --booking-json '{...}' --seat 1:1:28B --seat 2:1:28C \
  --customer-email owner@example.com \
  --customer-given-name Account --customer-family-name Owner
```

If Stripe Link is disconnected, explain the one-time virtual-card flow and
provide its connection link. If the user cannot use that connection, an
airline-site fallback is allowed only when its secure browser handoff or
provider-owned payment surface actually renders for the user. Do not offer
to receive a card number, expiry, security code, billing address, or other
payment credential in chat. Do not transfer chat-supplied card data into the
browser. If neither secure path is available, stop at the prepared itinerary,
say payment is blocked, and provide the exact safe handoff; do not invent a
chat-card workaround. Omit `--customer-*` when validation did not request them.

`book` refreshes and revalidates before any Stripe request. Its single approval
covers the itinerary, passengers, seats/fees, fare conditions, total, optional
first-time booking profile, one-time virtual card, 3DS, and immediate paid order.
Do not use Duffel balance, held-order, inline-card, or separate order/payment
flows.

The trusted approval must show compact passenger names, plus a separate lap-infant
row with name, birth date, accompanying adult, and `no seat`; city and airport
codes, flights, operating carriers, schedules, fare/cabin, selected seats,
masked loyalty, baggage, refund/change conditions, price breakdown, and legal
links. Label absent provider conditions as not stated.

After success, treat a requested loyalty account marked
`not_confirmed_on_order` as unverified, not rejected: explain that the booking
response did not confirm it, it may still be attached, and the user should
check with the airline using the PNR and add it only if absent. Do not claim
attachment failed solely because the response omitted it. Do not retry or
rebook a successful order to repair loyalty.

