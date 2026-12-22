# Multi-Connection Routing — same provider, multiple keys/PATs (VERIFIED Aug 14 2026)

Applies to Qoder PATs and any provider with multiple active connections in 9router.

## Source of truth (files read Aug 14 2026)

- `src/lib/db/repos/connectionsRepo.js`
  - `getProviderConnections({provider, isActive:true})` → rows from `providerConnections` table, sorted `priority` ASC (missing → 999).
  - `createProviderConnection()` → new connection gets `priority = max(existing priorities)+1` when not specified, `isActive` defaults true.
  - `reorderInTx()` → renumbers priorities 1..N by (priority ASC, updatedAt DESC).
- `src/sse/services/auth.js`
  - `getProviderCredentials(provider, excludeConnectionIds, model, options)` — the actual picker.
  - Mutex (`selectionMutex`) serializes selection to prevent races.
  - `getProviderConnections({provider: providerId, isActive:true})` then filters `excludeSet` + `isModelLockActive(c, model)`.
  - `preferredConnectionId` (from `options`) pins to a specific connection if available — skips strategy.
  - Strategy = `providerStrategies[providerId].fallbackStrategy` ?? `settings.fallbackStrategy` ?? `"fill-first"`.
  - `fill-first`: `availableConnections[0]` (already priority-sorted).
  - `round-robin`: `stickyRoundRobinLimit` (default 3); tracks `lastUsedAt` + `consecutiveUseCount` per connection; sticks with the most-recently-used while `consecutiveUseCount < stickyLimit`, else picks least-recently-used and resets count to 1.
- `src/sse/services/auth.js` → `markAccountUnavailable(connectionId, status, errorText, provider, model, resetsAtMs)` — on 401/429/5xx writes a `modelLock_<model>` cooldown + `testStatus:"unavailable"` + `lastError`, then chat handler adds the id to `excludeConnectionIds` and retries (`FALLBACK ⇄ NEXT ACCOUNT`). Cooldown expiry puts the connection back in rotation.

## Behavior summary

| Question | Answer |
|----------|--------|
| Merge several PATs into one connection? | ❌ No. No such feature. Concatenating keys in one `apiKey` fails. |
| How are they selected? | Priority ASC + strategy (fill-first default, or round-robin). |
| What does "stacked" mean in practice? | Separate connections, each with its own quota row; fallback spreads requests across them automatically. |
| Is quota summed? | ❌ No. `/api/usage/<connectionId>` is per-connection. Effective total = sum of all, consumed one connection per request. |

## Recommended setup for multiple keys

1. Create one connection per key (distinct `name`: "Qoder", "Qoder 2", ...).
2. Set `priority` so the soonest-resetting/expiring key is priority 1 (fill-first drains it first; round-robin gives it the first turn). Prevents a trial from expiring unused.
3. Choose strategy:
   - `fill-first` → drain one key at a time (failover to next on error/rate-limit).
   - `round-robin` + `stickyRoundRobinLimit:1` → strict A,B,C,D even spread.
4. Persist strategy via `PATCH /api/settings`:
   ```json
   {"providerStrategies": {"qoder": {"fallbackStrategy": "round-robin", "stickyRoundRobinLimit": 1}}}
   ```
   (Global: `fallbackStrategy` + `stickyRoundRobinLimit`. Per-provider override wins.)

## Reordering priorities (VERIFIED Aug 14 2026)

To set which connection is drained first, update each connection's priority via `PUT /api/providers/<id>`:

```bash
curl -s http://127.0.0.1:20127/api/providers/<id> -X PUT \
  -H "Content-Type: application/json" -b /tmp/9r_cookies.txt \
  -d '{"priority": 1}'
```

The response echoes the updated connection (`{connection: {priority, name, ...}}`). Priority is a plain int; lower = picked first. No rebuild needed — this is a DB write, takes effect immediately.

**Reset-date-based priority ordering** (use soonest-expiring/resetting PAT as priority 1 so a trial never expires unused): the usage endpoint returns an `expiresAt` ms timestamp that is the reset time for the quota:

```bash
curl -s http://127.0.0.1:20127/api/usage/<connectionId> -b /tmp/9r_cookies.txt
# → {"expiresAt": 1787939751086, ...}
```

Convert `expiresAt` ms → ISO (`new Date(ms).toISOString()`), sort ascending, assign priorities 1..N in that order.

## Bulk multi-PAT setup recipe (VERIFIED Aug 14 2026 — 7 Qoder PATs)

The full end-to-end sequence that works (each step verified):

1. Login once → cookie jar.
2. Create one connection per PAT: `POST /api/providers` `{"provider":"qoder","apiKey":"pt-...","name":"Qoder N","priority":N,"isActive":true}` (increment N; note the created connection id is under `connection.id`, not `id`).
3. Query `/api/usage/<id>` for every connection → read `expiresAt` → convert to ISO → sort → assign final priorities via `PUT /api/providers/<id>` `{"priority":K}`.
4. Set provider strategy to round-robin sticky 1 (even spread; auto-failover on error):
   ```bash
   # GET /api/settings → modify JSON → PATCH with the FULL object (settings endpoint is PATCH-only; PUT → 405)
   curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/settings | python3 -c "
   import json,sys
   s=json.load(sys.stdin).get('settings',json.load(sys.stdin))
   s.setdefault('providerStrategies',{})['qoder']={'fallbackStrategy':'round-robin','stickyRoundRobinLimit':1}
   s.setdefault('fallbackStrategy','fill-first')
   print(json.dumps(s))" > /tmp/settings.json
   curl -s -b /tmp/9r_cookies.txt -X PATCH http://127.0.0.1:20127/api/settings \
     -H "Content-Type: application/json" --data @/tmp/settings.json
   ```
   Merging into the full settings object (GET → modify → PATCH) preserves unrelated settings; do NOT send a partial object that overwrites the whole row.
5. Build a combo family (brainstorm/execute/review/deploy/daily sub-combos + a master combo that lists the sub-combo names) via `POST /api/combos`. Set the master's strategy via `PATCH /api/settings` `{"comboStrategies":{"<master>":{"fallbackStrategy":"round-robin"}}}` (mirrors how `buddy-master` is configured).
6. Verify: `GET /api/providers` (all active + priorities), `GET /api/combos` (all created), then ONE tiny `max_tokens` probe through the master combo to prove routing (≈0.37 credits — respect the no-quota-burn constraint).

## Verification commands

```bash
# login (cookie jar)
curl -s http://127.0.0.1:20127/api/auth/login -X POST \
  -H "Content-Type: application/json" -d '{"password":"admin123"}' -c /tmp/9r_cookies.txt

# list connections + priorities for a provider
curl -s http://127.0.0.1:20127/api/providers -b /tmp/9r_cookies.txt | python3 -m json.tool

# read current strategy config (settings is a single JSON row, key 'data')
node --input-type=module -e "
import {DatabaseSync} from 'node:sqlite';
const db=new DatabaseSync('/root/.9router/runtime/db/data.sqlite',{readOnly:true});
const row=db.prepare('SELECT data FROM settings WHERE id=1').get();
const d=JSON.parse(row.data);
console.log('global:', d.fallbackStrategy);
console.log('per-provider:', JSON.stringify(d.providerStrategies||{}, null, 1));
db.close();"
```

## Pitfall

`round-robin` needs `lastUsedAt`/`consecutiveUseCount` to be populated — first-ever request has neither, so it falls through to least-recently-used sort (still deterministic by priority). Don't read missing `lastUsedAt` as a bug.
