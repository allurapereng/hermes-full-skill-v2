# Brutal Self-Assessment Before Presenting (MANDATORY)

## Brutal Self-Assessment Before Presenting (MANDATORY)

**User explicitly demands honest assessment. Overclaiming wastes everyone's time.**

Before presenting ANY finding to the user, run this internal gauntlet:

1. **Severity honesty:** Map to platform's EXACT definitions. If you initially think "MEDIUM-HIGH", ask:
   - Is there direct fund loss? No → NOT HIGH
   - Is it permissionless? Requires admin/role → NOT HIGH
   - Are funds LOST or just DELAYED? Delayed → MEDIUM at best
   - Does the protocol correctly report/warn? (canDivest, maxDivestable) → reduces severity
   
2. **Duplicate risk honesty:** Don't be optimistic. If the closest known issue shares the same SYMPTOM (even with different root cause), set dup risk at 50%+, not 30%.

3. **Scope honesty:** Is the vulnerable component actually IN scope? External protocol behavior (e.g., Spark vault caps) may be considered "external dependency" by judges. Strategy rotation by authorized role may be "by design."

4. **Expected value calculation:**
   ```
   EV = P(accepted) × P(severity) × payout
   If EV < $500 and effort > 1 hour → recommend pivot instead
   ```

**Confirmed case (Flying Tulip Spark finding):**
- Initial claim: "MEDIUM-HIGH, 30% dup risk"
- After brutal validation: "LOW-MEDIUM, 50% dup risk, EV ~$2,800"
- User submitted anyway (positive EV), but expectations were correctly set

**The rule: Present the HONEST assessment first, not the optimistic one.** User will ask "validasi lagi" if you overclaim, wasting an entire validation cycle.

