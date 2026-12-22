# Mindset correction #10 — Verifying the vendor's security claims is NOT an audit

## Mindset correction #10 — Verifying the vendor's security claims is NOT an audit

**This is the correction a real operator had to give, verbatim:** *"kamu auditnya terlalu cepat,
berpikirlah seperti hacker, seperti exploiter, pakai all tools, dan carikan saya temuan yang
berharga."* ("Your audit was too fast — think like a hacker, like an exploiter, use all the tools,
and find me findings that are worth something.")

**Anti-pattern (what I actually did):**

The target published a rich `/security` page making precise, checkable claims — *"the public key
the Site ships cannot read or change waitlist data"*, *"a Cloudflare Turnstile bot check is verified
on our server"*, *"rate-limited per network address"*. I tested each claim, each one **held**, and I
wrote up "well-built, no reportable finding."

That is **compliance testing**, not attacking. It reliably terminates in a clean no-finding report
and it feels like rigour the whole way down, which is what makes it dangerous.

**The correct frame:**

> The vendor's security page is the **BRIEF**, not the **TEST PLAN**. Every claim is a falsifiable
> hypothesis — and, more usefully, a **map of the trust boundaries the authors actually care about**.
> Trust boundaries are exactly where bugs live. Read the claims to learn what to BREAK, then attack.

Concretely, from that same page:

| What I did (compliance) | What an exploiter does |
|---|---|
| Verified the anon key can't read the table → ✅ "claim holds" | `anon` is revoked — **which other role is not?** Supabase has `anon` AND `authenticated`. Revoking from one and forgetting the other is the classic bug. Sign up, get an `authenticated` JWT, retest. |
| Confirmed the endpoint validates input and returns generic errors | **Which conditions break the uniformity?** A distinct `409 duplicate` vs `200 ok` is a state-leaking oracle the authors didn't notice. |
| Confirmed Turnstile is enforced server-side | **Does the business check run BEFORE the captcha?** That ordering decides whether a leak is a curiosity or a mass-enumeration primitive — see the ordering test below. |
| Noted the CSP, HSTS, XFO headers are all present | Dead end. Headers are the *floor*, not the audit. |
| "No exploitable vulnerability found" | Found one (membership oracle) *on the same endpoint I'd already called clean.* |

**The tell, so you catch it in yourself:** if your draft report is a list of *"claim ✅ confirmed"*
rows, you did compliance. A real audit's report contains things **the vendor did not already know**.
If everything in your write-up is restating their own documentation back to them, you have found
nothing — regardless of how many claims you checked.

**Two concrete techniques that follow from this, both worth running on every claim:**

1. **Differential-response oracles.** Any endpoint returning a *distinct* status/body for a business
   condition is disclosing state. Enumerate the conditions (exists/not, member/not, taken/available,
   valid/invalid) and compare the responses. Then **test the ordering** — is the auth/captcha check
   before or after the business check?
   - check runs FIRST → the oracle is gated, per-query cost, **Low**
   - business check runs FIRST → the oracle is free and bulk-usable, **High**
   One request each with an invalid vs valid token settles it. Do not skip this test and guess a
   severity — it is the difference between a real finding and an inflated one.
2. **Role/principal matrix.** Wherever a policy names a principal ("the public key", "the website
   cannot", "anonymous users can't"), that is an enumeration prompt. List every principal the
   platform has (anon / authenticated / service_role / admin / other tenants / other env) and test
   each one against the same object. Testing one principal and declaring the object safe is the
   single most common way this anti-pattern produces a false negative.

**Guardrail against over-correction:** this correction is about *how you choose targets*, not about
inflating severity. The membership oracle above is genuinely Low — it is gated by a captcha per
query. Report it as Low and say so. "Think like an exploiter" means *find real things and size them
honestly*, not *call everything critical*. An inflated finding is a different failure of the same
skill.

---

