## 4. The invariants that actually break

State each as one sentence, then hunt the path that violates it.

- **Liquidation**: repay cap per call, dust path, and the proportional down-scaling when
  collateral is short must all keep `repay : collateral` at market rate plus the configured
  bonus. Check that the scaled repay and scaled collateral use the same ratio and that the
  remainder goes to the protocol, not to the liquidator.
- **Collateral withdrawal**: must decrement the recorded amount and split the balance; a
  withdrawal path that only splits (no decrement) lets the same collateral be reused.
- **Flash loan**: fee is `mul_div(amount, rate, scale)`, minimum 1 unit when rate > 0; `repay`
  must assert `repaid >= loan + fee` before joining the balance; overpay must be trimmed in the
  wrapper, otherwise the surplus is booked as revenue.
- **Share price** (`market_coin` / receipt token): mint floors `amount / price`, redeem floors
  `shares * price`, and the price must be non-decreasing (assert). Check whether the price
  denominator includes accrued interest and excludes revenue — a donation-style inflation
  attack is only possible if the underlying balance is externally transferable (internal
  `BalanceBag` is not).
- **Interest index**: `index += index * rate * dt / scale`. Truncation per accrual favours the
  borrower; frequent permissionless accrual therefore lowers effective interest. Report only if
  the effect is quantified, not as "rounding exists".
- **Oracle**: feed id must be bound to the registered object id (not the type name); confidence
  tolerance enforced; staleness checked on **both** sides (too old and too new); the timestamp
  stored for consumers must be the publisher's, not the local clock. A rule that returns
  `now` as `updated_time` makes any consumer check `now == last_updated` vacuous while the data
  is up to the staleness window old.
- **Whitelist / access**: every entry point that moves value must call the access assert. Entry
  points that only accrue interest, create an empty object, or consume a witness-typed key are
  not findings on their own — say so instead of reporting them.
- **Limiter**: window filter must not subtract below zero; verify the short-circuit
  (`len > timestamp_index || segment.index >= timestamp_index - len + 1`) before calling an
  underflow. `reduce_outflow` touching only the current segment is documented behaviour.
- **Admin paths** (cap-gated rule wiring, fee setters, hardfork storage writes): if only the
  holder of a capability can reach it, the correct severity is Low/Info. Do not inflate. Sweep
  them in one pass so the module is closed: `grep -n "public.*fun" app/*.move` and check each
  value-moving or parameter-writing function takes `&AdminCap` (or `&XOraclePolicyCap`) as its
  first argument. A mutator without a cap is only acceptable when it proves authorization another
  way — e.g. `freeze_protocol` checks `vec_set::contains(registry, sender)` plus an
  "already frozen" assert. Anything that moves coins with neither a cap nor a registry check is
  the finding; a cap-gated setter is not.

Deeper arithmetic (formulas, the exact scaling identity to check, limiter window)
`references/lending-invariants-deep.md`.

