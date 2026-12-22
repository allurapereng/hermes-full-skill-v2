# 9. Reading a VDP Page, and Honouring Its Scope

## 9. Reading a VDP Page, and Honouring Its Scope

### 9.1 Fetching the program page (two easy ways to waste a turn)

- **URL form is program-dependent — try BOTH, do not trust either claim blindly.** Verified
  2026-10-01 on `vinted-uab-mbb`: `https://bugcrowd.com/engagements/<slug>` returned **200** with
  the full page (107 KB), while `https://bugcrowd.com/<slug>` returned **404** — the exact
  inverse of the Kmart VDP case (where the bare slug worked and `engagements/` 404'd). So:
  curl both forms once, take whichever answers 200, and never conclude "the program is private
  or removed" from a single 404.
- **Some campaign JSON is public without auth — harvest it before you render anything.** With the
  engagement slug, these answered 200 anonymously (2026-10-01):
  `/engagements/<slug>/statistics` → `{"rewardedVulnerabilities":7,"averagePayout":"$421.42"}`
  (program maturity + whether it is worth the time), `/engagements/<slug>/scope_ranks` →
  `{"scopeRank":3}`, `/engagements/<slug>/hall_of_fames.json?latest=true`,
  `/engagements/<slug>/recently_joined_users.json`. Meanwhile
  `/engagements/<slug>/engagement_known_issues.json` answers
  `401 {"error":"You need to sign in or sign up before continuing."}` — the known-issues list
  needs the researcher session, so do not record it as "no known issues" when it is a 401.
  The rendered HTML also carries a `data-api-endpoints` attribute listing the rest of the
  campaign API surface (brief versions, announcements, changelog) if you would rather hit JSON.
- **The page is JS-rendered.** Raw HTML contains only meta tags and the api-endpoints blob; the
  scope table is not in it. Render with a real browser (`page.inner_text("body")`) to read
  Description / Targets / testing rules / exclusions, and save that text to the engagement log —
  it is the authority you will quote back when a triager disputes scope.

### 9.2 Scope discipline — enumerate broadly, TEST only what is named

The scope block names specific URLs ("This is the production environment" + a target table).
Subdomain enumeration will happily return far more than the scope names. **Do not test the rest.**

Worked example (Kmart Group VDP): subfinder returned **201** subdomains for the in-scope apex.
Of those, **76** were clearly non-production (`dev`, `dev2`, `sit`, `uat`, `sandpit`,
`nonprod`, `*-dev.apim`, `supplier-testing`) and the program's scope said only "production".
They were enumerated passively and **never actively tested** — say so explicitly in the report,
because it is a deliberate authorisation decision, not an oversight.

Also check for **cross-country endpoints hardcoded in the client bundle**: the AU bundle
contained `api.kmart.co.nz`, and the program explicitly excluded "stores in other countries".
That host was never contacted.

Practical triage of a subdomain list against a production-only scope:

| Pattern | Treat as |
|---|---|
| the exact URL(s) the scope names, plus the assets the app itself loads | in scope |
| `www.` / apex of the named domain, same production app | in scope |
| anything containing `dev`, `uat`, `sit`, `sandpit`, `nonprod`, `test`, `staging`, `qa` | **out of scope** unless named — enumerate passively, do not test |
| a different country's TLD or host (`api.*.co.nz` when scope is AU) | out of scope — do not contact |
| admin / supplier / contractor portals on the same apex | ambiguous: they are not "the online store" the scope describes. Ask or leave them, and record the decision |

### 9.3 The VDP usually states the signup identity
Programs commonly say "for account sign-ups please use your Bugcrowd email address". Use the
`@bugcrowdninja.com` alias (§7.1), and note it in "Notes for triagers". If the signup form
never mounts, that is an environment blocker to report — not a reason to invent an account.

### 9.4 Environment blockers belong in the report as coverage, not as a result
If the API host is unreachable, say exactly that and give the access matrix. A VDP report that
reads "no findings" while the account/cart/checkout surface was never reached is a false
negative that also looks like a claim of coverage. See `waf-stateful-bypass` →
`skills/security/waf-stateful-bypass/references/kmart-akamai-multilayer-case.md` for the matrix format.

---

