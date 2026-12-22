# ERC4626 First-Depositor Inflation / Donation Attack

## The Pattern

ERC4626 vaults compute shares as `assets * totalSupply / totalAssets()`. When
`totalSupply` is tiny (especially 0 or 1), an attacker can inflate `totalAssets`
by donating assets directly to the vault, making each share worth a huge amount
of assets. A subsequent depositor's assets then round down to **0 shares** — they
fund the vault but receive nothing, and the attacker redeems their inflated share
for the combined pot.

## Classic Attack Flow

```
1. Attacker deposits 1 wei            → totalSupply = 1 share
2. Attacker donates X assets directly → totalAssets = X + 1, supply still 1
   (now 1 share = X+1 assets)
3. Victim deposits Y assets (Y < X)   → shares = Y * 1 / (X+1) = 0  (rounds to 0)
   victim gets 0 shares, Y assets sit unclaimed in the vault
4. Attacker redeems 1 share           → receives X + 1 + Y assets
5. Attacker profit = Y (the victim's entire deposit)
```

The donation is NOT a sunk cost — the attacker recovers it on redeem. Net cost ≈ gas.

## Standard Mitigations

1. **Virtual assets/shares (OZ style):** compute conversions as
   `assets * (totalSupply + OFFSET) / (totalAssets() + 1)` where OFFSET = 10^decimals.
   The virtual shares absorb the donated value, making the attack unprofitable.
   OpenZeppelin ERC4626 does this via `_decimalsOffset()`.

2. **Minimum first deposit / threshold:** block donations or require
   `totalSupply >= 10^decimals` before allowing operations that could inflate price.

3. **Minimum liquidity minted to address(0)** (Uniswap V2 pair style): permanently
   lock a minimum amount of shares so supply can never return to a manipulable level.

## Detection Method (on-chain)

To check whether a deployed vault is protected by virtual shares, compare the
on-chain `convertToShares()` return against both formulas:

```bash
cast call $VAULT "convertToShares(uint256)(uint256)" 1000000 --rpc-url $RPC
# then:
#   VAS=0:    1000000 * totalSupply / totalAssets
#   VAS=1e18: 1000000 * (totalSupply + 1e18) / (totalAssets + 1e18)
# Whichever matches the on-chain return reveals the deployed VAS value.
```

If the on-chain value matches the VAS=0 formula exactly, the vault has NO virtual
share protection and is vulnerable when totalSupply is small.

## Case Study: Arcadia Finance V2 `donateToTranche()`

- V1 (`arcadia-lending`) protected `donateToTranche()` with
  `require(ERC4626(tranche).totalSupply() >= 10 ** decimals)`.
- V2 (`lending-v2`) **removed** that check, intending to rely on a `VAS`
  (Virtual Assets/Shares) parameter in `Tranche.sol`.
- On Base, both deployed Tranches (WETH `0x393893...`, USDC `0xefe328...`)
  were deployed with **VAS = 0** — verified on-chain via the convertToShares
  cross-check above.
- Result: `donateToTranche()` is permissionless and can inflate the share price
  with no protection. Classified **HIGH** (not CRITICAL) because the live pools
  already had non-zero totalSupply, so exploitation requires a fresh tranche or
  a return to totalSupply = 0 — a reachable but not immediate condition.

## Why HIGH not CRITICAL here

The vulnerable function is live and permissionless, but the exploit requires
`totalSupply == 0`. Existing pools have large supply, so they are not exploitable
right now; only new deployments (or a pool drained to zero) are. That conditional
exploitability is the HIGH/CRITICAL dividing line.
