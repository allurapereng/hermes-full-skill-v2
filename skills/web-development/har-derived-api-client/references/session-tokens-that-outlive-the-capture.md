# Session tokens that outlive the capture

## Session tokens that outlive the capture

A derived client dies with the access token captured in the HAR. If the site uses
a hosted identity provider (Privy, Auth0, Clerk, Firebase), capture the whole
session object from browser storage instead of just the header, and refresh it:

```js
// in the logged-in tab's console
copy(localStorage.getItem('<idp>:token'))   // e.g. privy:token
```

The stored value is usually JSON `{accessToken, refreshToken, identityToken}`.
Keep `refreshToken`; access tokens are commonly ~15 minutes.

- Sanitize whatever the operator pastes: strip surrounding quotes, whitespace,
  and a leading `Bearer ` — `Bearer "eyJ…"` yields 401 on a token that is fine.
- Read `exp` from the JWT payload (base64url middle segment) to know remaining
  life; refresh when < 60 s. Never log the token itself — print prefix/length/exp only.
- IdP refresh is a plain POST (Privy: `https://auth.privy.io/api/v1/sessions`
  with `privy-app-id` + `privy-refresh-token`); the response carries the new
  access token and a rotated refresh token — persist both.
- `401 {"message":"JWT token expired"}` means stale credential, not wrong one.
  Say so explicitly instead of reporting "auth failed".

Before writing any signup automation, check whether the login methods are even
open: passwordless/SIWE/OAuth init endpoints answer
`403 disallowed_login_method` with no account created. A closed method is a
product decision — there is no script that fixes it, so stop and ask the operator
to log in once.

Distinguish probe outcomes when mapping endpoints: **401** = path exists, needs
credentials; **400** = path exists, wrong parameter (a username may need a numeric
id); **404** = path does not exist. Try the older version prefix (`/v1/…`) too —
it often accepts friendlier identifiers than the current `/v2/…`.

