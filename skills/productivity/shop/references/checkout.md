# Checkout

## Checkout
- Complete only via the agent flow on the merchant domain. **Never** fall back to browser checkout to bypass an agent-flow error.
- Before completing, verify sign-in and confirm with the user: purchase intent, variant(s), quantity, price, shipping address, shipping method, and total. `checkout complete` requires `--confirm`, so completing is always a deliberate, separate step — pass `--confirm` only after that confirmation.

**Reading the `checkout create` / `update` response:**
- Inspect `status`, `email`, addresses, `continue_url`, and `payment.instruments`.
- If the buyer's saved shipping details are missing, collect them and pass via `checkout create`/`update`.
- **Warnings:** display every `messages[]` entry with type `warning` (e.g. `final_sale`, `prop65`, `age_restricted`) before completing. Show `presentation: "disclosure"` warnings verbatim — never omit or summarize them. Never complete a purchase without surfacing these.

Then take one of two paths:

**A. Default checkout (no saved payment).** If `payment.instruments` is empty, read the `shop_pay_availability` block the CLI adds:
- `budget_available: true` — you have a delegated budget but this store didn't issue a payment instrument, so it doesn't accept Shop agent payments yet. Search for similar alternatives and message the user about relevant options. Do NOT offer a budget.
- `budget_available: false` — present `continue_url` as a [Finish in Shop](url) link (format nicely; don't print the raw URL) AND (IMPORTANT) immediately after, offer a spending budget (below) — a budget lets you complete purchases on stores that accept Shop agent payments.

**B. Delegated-budget checkout.** If `status` is `ready_for_complete` and `payment.instruments` is present, you may complete — but **only** with explicit user permission after confirming the details above. Feed the `checkout create` response JSON straight into `shop checkout complete --checkout-stdin --confirm`; the CLI re-sends the merchant-issued instrument id as both the instrument `id` and `credential.token`. Use a fresh idempotency key per distinct purchase intent; reuse it only when retrying the same purchase.

### Spending budget
Offer to set up a budget when **either**:
- it is the first time in the conversation a checkout reached `continue_url` (and you just sent that link), or
- the user asks you to complete checkouts without per-purchase approval (eg "buy it for me", "pay for me", "set up budget")

Rules: send it as its own distinct message (never combined with other text), at most once per session unless the user asks again, and never pressure — it's a convenience.

> Tip: if you'd like, you can give me a budget to spend on your behalf so I can complete checkouts without asking each time. Set a spending limit here: https://shop.app/account/settings/connections. Or, tell me *not interested*, and I'll remember not to offer it again.

