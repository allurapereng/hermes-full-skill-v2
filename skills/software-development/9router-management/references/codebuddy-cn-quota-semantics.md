# CodeBuddy CN — Quota Semantics (Monthly vs Bonus Pack)

Source: `open-sse/services/usage/codebuddy-cn.js` + `open-sse/providers/registry/codebuddy-cn.js`.

## The Two Quota Types (from Tencent billing API)

Tencent's `get-user-resource` endpoint returns `Accounts[]`, each with two clock fields:
- `CycleStartTime` / `CycleEndTime` — the *current cycle* window
- `DeductionEndTime` — when the package resource finally expires

9router classifies each account by the gap between those two:

| Type | Detection | Meaning | UI label |
|------|-----------|---------|----------|
| **Refill pack** (基础体验包) | `DeductionEndTime - CycleEndTime > 2 days` | Recurring allowance; resets at `CycleEndTime` | `Monthly` (or Weekly/Daily by cycle length) — shows "Resets in" |
| **Bonus pack** (活动赠送包) | `DeductionEndTime == CycleEndTime` (within 2d) | **One-shot promo credits**; expire permanently | `Bonus Pack N` — shows "Expires in" |

Balances:
- Refill: read from `CycleCapacityUsedPrecise` / `CycleCapacitySizePrecise` (live cycle numbers)
- Bonus: read from plain `CapacityUsedPrecise` / `CapacitySizePrecise` (lifetime numbers)

## Key Answer for Users: "Can I force the bonus to be used first?"

**No setting exists in 9router.** The usage handler is read-only — it surfaces both packages but never influences which one Tencent deducts from. Deduction order is server-side (Tencent). 9router just sends requests with the same token; Tencent decides.

What's true:
- Bonus Pack = one-shot, never refills, expires for good.
- Monthly = refills at cycle reset; unused balance is lost/replenished (not carried over).
- They are separate packages on the same account; there is no "monthly first" or "bonus first" switch in 9router.

Practical options to give the user:
1. Route more traffic through `cbcn/*` models (the only lever 9router controls). If Tencent deducts soonest-expiring first, bonus (which expires first) gets consumed.
2. Check the CodeBuddy CN web account (`copilot.tencent.com`) for a package-order toggle.
3. Ask Tencent/CodeBuddy support directly about deduction order.

## Typical "codebuddy-cn has two rows" reading
```
Monthly       430.82 / 500   (resets in 17d)
Bonus Pack 1  0 / 1,500      (expires in 19d)
```
Interpretation: monthly is 86% consumed at ~25/day; bonus is untouched. If bonus consumption doesn't happen automatically, the 1,500 is dead money that will lapse — flag it so the user can decide.

## Endpoint (for future debugging)
- Usage: `POST https://copilot.tencent.com/v2/billing/meter/get-user-resource` (body `{}`, auth `Bearer <token>`) → `data.Response.Data.Accounts[]`.
- Chat: `POST https://copilot.tencent.com/v2/chat/completions` (`forceStream: true`).
