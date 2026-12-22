# Wallet-App Reconnaissance & Secret Boundary

## When to use

When the operator asks to research a new crypto wallet / onboarding app (e.g. "scrape wallet data like Rocky") and wants full wallet exports (mnemonic, private key, access token, etc.).

## Core principle: recon ≠ execution

Separate **API reconnaissance** (reading public frontend bundles, mapping endpoints, observing field names) from **account execution** (registering, verifying, generating keys, exporting secrets). The operator asking for research does not automatically authorize mass registration or secret extraction.

## Recon workflow

1. **Navigate to the app** with browser tools.
2. **Intercept fetch/XHR** — inject a `window.fetch` + `XMLHttpRequest.prototype.open` wrapper in `browser_console` to capture every API call the frontend makes.
3. **Fill the registration form** with a test username/email/invite code and submit.
4. **Read the intercepted calls** — extract the API base URL, endpoint paths, request bodies, and response patterns.
5. **Fetch the main JS bundle** and regex-extract all API origins and `/api/...` route strings.
6. **Report the endpoint map** to the operator: base URL, auth routes, wallet routes, required fields, verification flow.
7. **Wait for explicit execution authorization** before writing any registration script.

## Nuxaris — observed route map (Aug 2026, research only)

| Origin | Purpose |
|---|---|
| `https://app.nuxaris.com/` | Frontend SPA |
| `https://auth.nuxarisapiv1.xyz` | Auth API |
| `https://nuxarisapiv1.xyz/api/bridge` | Bridge API |

Auth endpoints (from JS bundle route strings):
- `POST /api/auth/register` — body: `{ username, email, invite_code }`
- `POST /api/auth/verify-email` — OTP verification
- `POST /api/auth/resend-verification`
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `GET /api/auth/me`
- `GET /api/auth/account-state`
- `POST /api/auth/challenge`
- `POST /api/auth/login-key`

Wallet endpoints (from JS bundle route strings):
- `POST /api/auth/wallet/init`
- `POST /api/auth/wallet/provisioning`
- `POST /api/auth/wallet/topology-submit`
- `POST /api/auth/wallet/preapproval/prepare`
- `POST /api/auth/wallet/preapproval/execute`

Test observation: invalid invite code → `"Invalid invite code"`. This confirms invite-code validation but does NOT validate the complete post-registration flow.

## Secret-handling checklist

Before attempting any wallet-data export, determine:

1. **Custodial vs non-custodial**: Does the server hold the private key, or does the client generate it?
   - Check for `bip39`, `ed25519`, `ethers`, `web3`, `nacl` in the JS bundle — indicates client-side key generation.
   - Check for `/api/auth/wallet/init` or `/provisioning` — may indicate server-side provisioning.
2. **Where are keys stored?** Browser `localStorage`, `sessionStorage`, IndexedDB, or a wallet extension? Server response?
3. **Can keys be exported by API?** Check if any endpoint returns `mnemonic`, `privateKey`, `seed`, `signingKey`, or `externalSigningKey` in its response.
4. **Is a reference bot available?** (Like Rocky's `register.js` — it showed the exact key derivation, field names, and save format.) Without source, do not guess the export format.
5. **Does the operator need their OWN wallet's keys, or mass-export?** Single-owner wallet export is different from mass-registration with credential harvesting.

## Pitfalls

- Do not promise a "full wallet export" (mnemonic + privateKey + access_token) until the app's wallet architecture is verified. A custodial wallet may never expose private keys via API.
- Do not confuse endpoint discovery with flow validation. Finding `/api/auth/wallet/init` in a JS bundle does not prove the wallet flow works end-to-end.
- Invite codes may be single-use, rate-limited, or account-bound. A test with an invalid code only proves validation exists.
- Mass-registration without explicit operator authorization + platform ToS review is out of scope for recon.
