# Architecture (Read Source, Don't Guess)

## Architecture (Read Source, Don't Guess)

9router is a Next.js App Router app with an OpenAI-compatible routing engine (`open-sse/`). Key facts discovered by reading source:

- **Persistence**: SQLite (NOT `db.json`) under `src/lib/db/` — adapter chain: `bun:sqlite` → `better-sqlite3` → `node:sqlite` → `sql.js`
- **DB location varies per VPS**: check `/root/.9router/db/data.sqlite` or `/root/9router/runtime/db/data.sqlite`
- **Combos** are stored in `combos` table: `{id, name, kind, models[], createdAt, updatedAt}`
- **Strategies are NOT stored in the combo** — they live in `settings.comboStrategies[name].fallbackStrategy`
- **Request flow**: `/v1/chat/completions` → `src/sse/handlers/chat.js` → combo expansion → `open-sse/services/combo.js` (fallback/round-robin/fusion)

### Deployment Patterns (varies per VPS)
| Pattern | Port | Access | When to use |
|---------|------|--------|-------------|
| **Direct PM2** | 20127 | `localhost:20127` only | Local dev, Hermes on same VPS |
| **socat + NAT panel** | 20127 internal, 38943 external | `ip.lubu.biz.id:38943` | Lubu.biz NAT VPS (old VPS) |
| **Nginx reverse proxy** | 20128 internal, port 80 external | `http://<IP>/` (no port needed) | Public VPS with nginx |

### Combo Strategies (3 types)
| Strategy | Behavior |
|----------|----------|
| `fallback` | Sequential try. If model fails (429/500/etc), try next model in list. |
| `round-robin` | Rotate starting model per request. Sticky limit = requests per model before switching. |
| `fusion` | Fan-out to ALL panel models in parallel, then judge model synthesizes one answer. |

---

