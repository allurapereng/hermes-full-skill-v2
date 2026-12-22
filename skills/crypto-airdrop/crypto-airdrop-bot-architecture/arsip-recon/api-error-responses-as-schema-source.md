# Read the API's OWN error responses — the schema is usually IN the 400

Two independent wins in one session (Aug 2026) came from the same move: **send a deliberately
malformed request and read what the server complains about.** Faster, more accurate, and cheaper
than deobfuscating a minified bundle — and *authoritative*, because it's the server's real
validator talking, not your reading of client code.

---

## 1. OpenAPI-backed servers hand you the full schema on a 400

**Lattice** (`app.lattice.cash`, Huma/OpenAPI Go backend). Posting `{}` to
`/api/v1/auth/register/finish` returned the **entire JSON Schema** of the request body inline in
`detail`, including per-field descriptions:

```
POST /api/v1/auth/register/finish  {}
→ 400 "request body has an error: doesn't match schema #/components/schemas/FinishRegistrationInputBody"
   + full properties list:
     masterEncryptedEd25519PrivateKeyPkcs8  "Ed25519 PKCS#8 DER private key encrypted with master key (base64url)"
     masterKeyIvEd25519PrivateKeyPkcs8      "IV for Ed25519 PKCS#8 DER private key encryption (base64url)"
     masterEncryptedSigningKey              "Signing key encrypted with master key (base64url)"
     masterKeyIv, wrappedMasterKey, wrappedMasterKeyIv
     publicSigningKey                       "secp256k1 compressed public key (base64url)"
     publicEd25519Key                       "Ed25519 public key (base64url)"
     passwordSalt                           "PBKDF2 salt ... (base64url, 32 bytes)"
     passwordEncrypted, prfEnabled, sessionToken, credential
     required: [sessionToken, credential]
```

That is the whole client-side-encryption contract — key types, encodings, byte lengths — handed
over for free. Same trick gave field constraints elsewhere:

```
POST /api/v1/auth/register/begin  {"username":"ab"}
→ 400 'Error at "/username": minimum string length is 4'
   Schema: { maxLength: 15, minLength: 4, type: "string" }
```

**Do this FIRST on any documented-looking API** (`about:blank` / RFC7807 problem+json bodies,
`#/components/schemas/...` in the detail = OpenAPI backend). One junk POST per endpoint replaces
an hour of bundle grepping.

## 2. A `reason` code in the 400 beats guessing types from the bundle

**Interstice** `/api/account/progress` with `event: "role_select"`.

Bundle said the payload gains two extra fields for that event:
```js
..."role_select"===e.event ? { revision:e.revision, queuedAt:e.queuedAt } : {}
```
First attempt sent `revision: 1` (integer) → the server named the problem exactly:
```
400 {"ok": false, "reason": "invalid_role_revision"}
```
Going back with that keyword found the validator:
```js
if (... "string" != typeof r.revision || "number" != typeof r.queuedAt
    || !Number.isSafeInteger(r.queuedAt) || r.queuedAt < 0 ...) return null;
```
and the generator:
```js
function u(){ return crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}` }
// used as → revision: u(), queuedAt: Date.now()
```
So `revision` is a **UUID string**, not a counter. Two lessons:

- **A named `reason` is a search key.** Grep the bundle for the concept it names (`revision`)
  and you land on the validator, which states the exact type.
- **Mirror the client's generator, don't invent a plausible value.** Any field the web app
  produces with `crypto.randomUUID()` / `Date.now()` must be produced the same way. "It's a
  version so an int seems right" is exactly the kind of guess that costs a round trip.

## 3. Silent-success fields are how you spot a half-working flow

The same call reported `role_select: False | product_pick: True` on three consecutive accounts.
Because `product_pick` doesn't carry `revision`/`queuedAt`, it always passed — so the *contrast*
between two sibling events on the same endpoint localized the bug immediately. When a batch of
sub-actions runs, **log each one's pass/fail separately**; a single aggregate "tasks done" boolean
would have hidden this for 151 accounts (it did, in the older bot — those accounts have an empty
`role` field for exactly this reason).

## 4. Do NOT over-read a difference you can't explain

Same session, counter-example worth remembering. Probing `/api/auth/request-code` for three emails:

| email | body |
|---|---|
| A (login works) | `{"ok":true,"message":"If that email has an account, a code is on the way."}` |
| B (invented, never registered) | `{"ok":true,"message":"If that email has an account..."}` |
| C (OTP never arrives) | `{"ok":true}` |

C is genuinely different from A and B — but A and B being identical means the `message` variant
canNOT mean "email not found" (A's OTP does arrive). The honest conclusion was **"C is treated
differently, cause unknown"**, and saying so was correct. Two failure modes to avoid:

- Building a confident theory ("message = not registered") off a 2-sample comparison, then
  reversing it when the third sample lands. State the raw observation, then the hypothesis, and
  label which is which.
- Comparing responses across **different endpoints** and treating the shapes as comparable.
  `/api/signup/send-code` returning bare `{"ok":true}` is normal for that route; it says nothing
  about `/api/auth/request-code` returning the same bytes. Only compare same-endpoint responses.
