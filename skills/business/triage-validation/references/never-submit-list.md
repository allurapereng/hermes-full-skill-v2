## NEVER SUBMIT LIST

Submitting these destroys your validity ratio.

```
Missing CSP / HSTS / security headers
Missing SPF / DKIM / DMARC
GraphQL introspection alone (no auth bypass, no IDOR demonstrated)
Banner / version disclosure without working CVE exploit
Clickjacking on non-sensitive pages (no sensitive action PoC)
Tabnabbing
CSV injection (no actual code execution shown)
CORS wildcard (*) without credential exfil proof of concept
Logout CSRF
Self-XSS (only exploits own account)
Open redirect alone (no ATO or OAuth theft chain)
OAuth client_secret in mobile app (known, expected)
SSRF DNS callback only (no internal service access or data)
SSRF whose only "evidence" is the request URL reflected in the error page — strip the URL's own tokens from the body before looking for metadata markers (§5d)
OPTIONS (or any verb) answered the same way for a random path — 204/405 from the edge is CDN behaviour, never an auth bypass (§5e)
Client-bundle keys that ship by design (AIza…/Firebase/maps/analytics/vendor tag managers) — the browser is meant to have them
Public API schema/docs endpoints (/openapi.json, swagger) and public storefront GraphQL answering introspection with no non-public field

