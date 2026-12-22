## Pitfalls

- A Move `u64` subtraction that underflows aborts the transaction; `now - 30` at chain age < 30 s
  is a genesis/testnet-only DoS, not a finding on a live chain.
- Vendored packages (`pyth`, `wormhole`, `switchboard`, `supra`) dominate LOC — read them only for
  the binding the protocol relies on (feed id, staleness, exponent), not as audit surface.
- Test names lie: a case called `*_error` may assert that the second registration *succeeds*.
  Read the assertion body before calling a guard dead.
- `floor` on both mint and redeem is correct; "rounding hurts the user" is not a vulnerability
  unless a path rounds in the user's favour.
- Do not put the cloned repo inside the workspace archive used for "reset tooling" — see
  `vps-full-backup`; back up `findings/`, `scope.md`, `forms/` only.
