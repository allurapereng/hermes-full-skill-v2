# POC Consistency Rule (HARD RULE)

## POC Consistency Rule (HARD RULE)

When generating **multiple deliverables** (e.g., PDF report + screenshots + BUGCROWD_SUBMISSION.md + submission form text), the PoC content **MUST be identical** across ALL of them.

**User explicitly caught this twice:**
1. "POC yg ad di submission.md dgn yg ad d pdf kok beda?" — PDF POC differed from submission guide
2. Screenshots showed DIFFERENT account_id, player_id, endpoint hosts, and request bodies than the text narrative — making the report look fabricated/reconstructed

**How to enforce — SINGLE-SOURCE-OF-TRUTH pattern:**
1. Define ALL PoC data as Python constants at the TOP of the generation script:
   ```python
   OWNERSHIP_ID = "fad6fac2-..."
   ACCOUNT_ID = "s-00001337"
   PLAYER_ID = "p-maJF0Dg9QRijpfb"
   SECRET = "poc_test_secret_12345"
   BASE_AUTH = "https://auth-public-api.live.aurory.io"
   ```
2. The SAME constants drive: PDF text, PDF code blocks, screenshot text, AND submission.md
3. After generation, MANUALLY VERIFY these values match across ALL outputs:
   - account_id in PDF text == account_id in screenshots
   - endpoint host in PDF text == endpoint host in screenshots
   - request body in PDF text == request body in screenshots
   - account_id/player_id in submission.md == PDF == screenshots
4. Never hardcode different values in different generators

**CVSS Pitfalls (user caught these):**
- **UI:R vs UI:N**: If IDOR enumeration works WITHOUT victim interaction (attacker just guesses/brute-forces ownership_id), score it UI:N, not UI:R. UI:R is only when victim must click a link or perform an action.
- **Scope:Changed**: Don't use generic justifications ("impacts client account security boundary"). Scope Changed requires that exploitation in one component affects security authority of a DIFFERENT component outside its control. If you can't prove this, use Scope:Unchanged.
- **expires_at edge case**: If your PoC ownership record has expires_at BEFORE the report submission date, it looks sloppy. Always set expiry well into the future.



