## Rounding Direction Audit (high-value for lending/AMM)

For every state-changing function in a lending protocol, document the rounding direction:

```
Function      Rounding    Favors      Safe?
─────────────────────────────────────────────
add (supply)  floor       protocol    ✅ user gets fewer shares
remove        ceil        protocol    ✅ user burns more shares
draw (borrow) ceil        protocol    ✅ user gets more debt shares
restore       floor       USER        ⚠️ user burns fewer debt shares
```

**The `restore` floor is intentional** — it creates a dust debt (1 phantom share) that prevents users from fully closing positions. This is a LOW severity finding at most (user OWES the phantom share, doesn't gain).

**Z3 verification pattern for rounding:**
```python
# Check: can draw+restore same amount create profit?
drawnShares = ceil(amount * RAY / index)
restoredShares = floor(amount * RAY / index)
gap = drawnShares - restoredShares  # always >= 0
# User OWES gap shares → cannot profit → SAFE
```

