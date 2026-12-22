# Multi-Connection Routing (same provider, multiple PATs/keys)

## Multi-Connection Routing (same provider, multiple PATs/keys)

When a provider has several connections (e.g. multiple Qoder PATs), 9router does **NOT** merge them — each connection is independent with its own quota row (`/api/usage/<id>`). The effective total is the sum only because requests spread across them via fallback. **Never concatenate PATs/keys into one `apiKey` field** — it fails; each key = its own connection.

Selection logic (read from source, verified Aug 14 2026):
- `getProviderConnections({provider, isActive:true})` in `src/lib/db/repos/connectionsRepo.js` sorts by `priority` ASC (missing = 999).
- `getProviderCredentials()` in `src/sse/services/auth.js` picks the connection: `preferredConnectionId` pin → else strategy.
- Strategy = `settings.fallbackStrategy` (global) or `settings.providerStrategies[providerId].fallbackStrategy` override:
  - **`fill-first` (default)** — always pick lowest-priority connection until it errors/rate-limits; `markAccountUnavailable()` locks it (model lock + cooldown) and it falls to the next. After cooldown it's available again and picked first again. Drains one account at a time.
  - **`round-robin`** — `stickyRoundRobinLimit` (default 3) = use current connection N consecutive times, then rotate to least-recently-used. Set `1` for strict A,B,C,D rotation (even spread).
- Per-provider strategy lives in the `settings` row as JSON, e.g.:
  ```json
  "providerStrategies": {"qoder": {"fallbackStrategy": "round-robin", "stickyRoundRobinLimit": 1}}
  ```

**Advice to give users who hold multiple PATs** (this is the "merge or separate?" answer): keep them as SEPARATE connections; set `priority` so the soonest-expiring/resetting PAT is priority 1 (used first → never wasted); choose `round-robin` sticky 1 for even distribution or `fill-first` to drain one at a time. Same mechanics apply to any provider with multiple connections, not just Qoder. Full reorder recipe (PUT priority, reset-date ordering from `expiresAt`, bulk N-PAT setup with settings PATCH merge, combo family convention): see `references/multi-connection-routing.md`.

---

