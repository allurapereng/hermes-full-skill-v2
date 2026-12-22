# Lending invariants — arithmetic to verify line by line

Depth for `move-lending-protocol-audit`. Each section states the identity that must hold and
what a violation looks like on chain.

## 1. Liquidation cap and down-scaling

Per-call repay cap (total debt value across all debt types, not per asset):

```
max_repay_usd   = total_debts_value_usd / LIQUIDATION_CAP_DIVISOR
max_repay_token = total_debts_value_raw * debt_scale / (DIVISOR * debt_price_raw)
```

Working at the raw `u64` level (`fixed_point32::get_raw_value`) avoids the 1/DIVISOR rounding.
Check that the cap uses **total** debt so splitting a position across assets cannot bypass it.

Dust exception: when total debt value ≤ dust threshold, full repay is allowed. The health check
must run **before** the dust branch — otherwise a healthy small position becomes liquidatable.

When collateral is short, all three outputs scale by the same ratio:

```
scaled_repay    = actual_repay * total_collateral / total_needed
scaled_liq      = total_collateral * liq_amount / total_needed
scaled_protocol = total_collateral - scaled_liq        // remainder to protocol
```

Violation: `scaled_repay` computed with a different denominator than `scaled_liq` — the
liquidator then pays less per unit of collateral than the bonus allows.

## 2. Debt → collateral conversion

```
exchange_rate      = (collateral_scale / debt_scale) * (debt_price / collateral_price)
liquidator_amount  = debt_amount * exchange_rate * (1 + liq_discount)
protocol_amount    = debt_amount * exchange_rate * liq_revenue_factor
```

Precompute as fixed-point before the final `u64` multiply. Verify the sum of bonuses is bounded
in the risk model; an unbounded `liq_discount` lets a liquidator take more collateral than the
repaid debt is worth.

## 3. Share price / receipt token

```
price   = (cash + debt - revenue) / market_coin_supply
mint    = floor(underlying / price)
redeem  = floor(shares * price)
```

Assert `new_price >= old_price`. If the underlying balance is an internal `BalanceBag`
(not externally transferable), a donation/inflation attack is not reachable — do not report it.

## 4. Interest index

```
time_delta  = now - last_updated
index_delta = borrow_index * (time_delta * rate) / 2^32 / interest_rate_scale
borrow_index += index_delta
```

Truncation favours the borrower on every accrual. Quantify before reporting: calls per block ×
index delta loss, expressed in USD per day, or it is rejected as "dust rounding".

## 5. Oracle timestamp

A rule that builds the feed as `price_feed::new(value, now)` — using the local clock instead of
the publisher timestamp — defeats a consumer check of the form `now == last_updated`. The
consumer believes the price is current while it can be up to the staleness window old.
Complementary check: is there a "too new" bound at all, or only "too old"? Asymmetric bounds
between rule implementations (30 s one-sided vs 60 s two-sided) are worth naming as an
inconsistency, not as a Critical.

## 6. Limiter window

```
len        = number of segments in a cycle
window     = segments with index >= timestamp_index - len + 1
filter     = (len > timestamp_index) || (segment.index >= timestamp_index - len + 1)
```

The left side of `||` short-circuits the subtraction while the chain is younger than one cycle.
Confirm the short-circuit before reporting an underflow. `reduce_outflow` adjusting only the
current segment means a repayment lands in the segment of the repayment time, not of the borrow —
net outflow, documented.
