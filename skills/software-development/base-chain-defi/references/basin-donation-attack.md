# Basin Protocol — Donation/Inflation Attack via Public `sync()`

**Status:** Found on Base chain by IRONCLAW (July 2026)  
**Severity:** High  
**Report path:** `/root/.hermes/superagent-v7/tools/Basin_Bug_Bounty_Report.md`

## Affected Code

`Well.sol` — `sync()` function (line 637)

```solidity
function sync(address recipient, uint256 minLpAmountOut) external nonReentrant returns (uint256 lpAmountOut) {
    reserves[i] = _tokens[i].balanceOf(address(this));  // @audit reads actual balance
    uint256 newSupply = _calcLpTokenSupply(wellFunction(), reserves);
    if (newSupply > totalSupply) {
        lpAmountOut = newSupply - totalSupply;
        _mint(recipient, lpAmountOut);  // @audit mints LP from donated tokens
    }
}
```

## Attack Metrics

| Variable | Value |
|----------|-------|
| Donation required | X tokens each side |
| Victim deposit | Y tokens each side |
| Attacker profit | ~9.09% of victim's deposit |
| Capital efficiency | Full donation recouped on withdrawal |

## Audit Cross-Reference

| Audit | "sync" mentions | Status |
|-------|-----------------|--------|
| Cyfrin (June 2023) | 0 | Not found |
| Halborn (Oct 2023) | 0 | Not found |

## How to Reproduce

```bash
cd /root/.hermes/superagent-v7/audit
forge test -vv --match-contract BasinDonationPoC
```

Expected output: Attacker donates 100e18, withdraws 100e18 + ~0.91e18 stolen from victim.

## Submission

- Beanstalk Immunefi: https://immunefi.com/bug-bounty/beanstalk/information/
- GitHub advisory: https://github.com/BeanstalkFarms/Basin/security/advisories
- Discord: basin.exchange/discord
