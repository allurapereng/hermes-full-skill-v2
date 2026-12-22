# Concrete case — Ample Earn (HackenProof, 2026)

`AmpleEarn.setMerkleRoots` (in scope via `AmpleEarnFactory`, Base `0x62b304519ee30E205621920454c2802fB99DCa67`) uses `_msgSender()`:

```solidity
address msgSender = _msgSender();
if (!isPayoutManager[msgSender] && msgSender != owner()) revert AmpleErrorsLib.NotPayoutManagerRole();
```

An EVC **operator** of the owner routes `evc.call(vault, owner, 0, setMerkleRoots(attacker-as-sole-winner))`,
then `claimPayout` drains `PAYOUT_RESERVE` (100% of pooled yield). Depositor principal survives → silent theft.

- Severity: High impact / Medium likelihood (Medium–High). Distinct from acknowledged Pashov v2 [L-06] (onlyOwner), since `setMerkleRoots` is `isPayoutManager || owner`.
- Fix: `_msgSenderOnlyEVCAccountOwner()`. Same audit needed for `AmpleEarnFactory.createAmpleEarn` (also only `onlyOwner`).
- Live recon notes: Base router `localEid = 30184`; peers set for Monad `30390` and Arbitrum `30110`; `peers(30184)==0` so `_origin.srcEid == localEid` is unreachable in `_lzReceive`. All 13 Base vaults have `fee == 1e18` and `feeRecipient == PAYOUT_RESERVE`.
- Local harness pattern: `MockEVC` + `MockStrategy` (plain OZ ERC4626) + `AmplePerspective/Factory`, seed yield by `usdc.mint(address(strategy), yield)`.
