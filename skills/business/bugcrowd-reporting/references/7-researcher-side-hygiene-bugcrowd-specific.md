# 7. Researcher-Side Hygiene (Bugcrowd-specific)

## 7. Researcher-Side Hygiene (Bugcrowd-specific)

These are program-rule items that affect submission quality even though they're not part of the report body itself.

### 7.1 Account email — Bugcrowdninja alias

Most Bugcrowd-managed programs ask researchers to use their `@bugcrowdninja.com` alias as the account email on the target. This flags traffic as friendly-tester to the target's fraud team. Steps:

0. **This operator's alias is `mrfz@bugcrowdninja.com`** (Bugcrowd handle `mrfz`). Use it
   verbatim for program sign-ups; do not substitute the gmail address, and do not guess a
   different handle.
1. Sign up for the target using that alias (format is `handle@bugcrowdninja.com`)
2. If you already have an account, update the email to the alias before testing
3. If the program offers a contact path for multi-account testing, use that to coordinate additional aliased accounts (`alias+test1@bugcrowdninja.com`, etc.)
4. Document the alias in the report's "Notes for triagers" section so the triager can correlate test traffic in their logs

### 7.2 Account-state restoration after PoC

After demonstrating any state-changing action (password change, email change, device removal, money transfer):

1. Restore the account to its pre-PoC state immediately (e.g., revert the password to what it was)
2. Document the restoration in the report — *"Account state was restored immediately after the PoC."*
3. If restoration is impossible (e.g., a sent email cannot be unsent), document the residual state honestly

### 7.3 Cookie / session rotation after submission

After submitting any report that includes session-cookie-derived evidence:

1. Log out and log back in to rotate the session cookie
2. Any cookie value visible in screenshots / HARs you submitted is now dead
3. Optionally, rotate the test-account password to a fresh value not used elsewhere — that way passwords visible in PoC screenshots are also dead

### 7.4 If the test account gets locked

1. Don't create a second account to bypass the lock — that looks like fraud
2. Email the program-specific contact (if provided) with your Bugcrowd username and the report ID
3. Wait for the program team to unblock you; testing during the lock period damages credibility

### 7.5 Account auto-restricted seconds after signup (anti-fraud, not a bug)

A brand-new account can be locked before you perform a single test action. On Vinted (2026-10-01)
the first navigation after a *successful* registration resolved to `/main/banned`, and
`GET /restrictions/api/v1/user-restrictions` returned
`{"permitted_actions":[1,2],"restriction_type":2}`.

Read it correctly: the trigger was the **signup itself** — an automated browser session plus a
datacentre/VPN egress. The `@bugcrowdninja.com` alias is what the brief asks for, so it is not the
problem on its own; it is the combination that scores. Consequences and the right moves:

- **Do not** re-run the registration flow or create a second account to get around the block. That
  is precisely the abuse pattern the program is defending against, and it costs credibility.
- File a support ticket that names the exact account (login, id, email) and quotes the exact
  evidence (endpoint + response body), and states plainly that **no testing had occurred** from the
  account. Ask for either an unblock or the signup path they prefer (allow-listed IP, program-
  provisioned researcher account, specific method). Keep it factual — no accusations, no theories.
- The fastest legitimate route in parallel: have the operator sign up in their **own** browser from a
  residential IP, then hand the session cookies to the harness. That is faster and cleaner than
  fighting the bot wall.
- While blocked, redirect the round to the parts of the scope that need no account (secondary hosts,
  static marketing properties, the mobile binary), and state that split explicitly in the coverage
  statement. Do not report an empty round and do not report the restriction as a finding.

---

