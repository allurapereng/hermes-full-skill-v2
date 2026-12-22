# PM2 Office Room — Panduan Setup & Troubleshooting

## Konsep

Mengadaptasi [Claude Office](https://github.com/W17ant/Claude-Office) untuk menampilkan PM2 processes sebagai karakter kantor isometric pixel art. **Generasi 1** pakai Vite + React canvas 2D. **Generasi 2 (upgrade)** pakai Next.js + PixiJS 8 WebGL dari [paulrobello/claude-office](https://github.com/paulrobello/claude-office) — full animasi, multi-floor, pathfinding, XState machine, A* pathfinding.

## Arsitektur Dasar

```
pm2 list (polling 5s)
  → pm2-monitor-v2.js (agent state machine dengan safePostEvent)
    → POST /event ke server/index.js (Express + WebSocket + serve frontend static)
      → Express jalankan: startPm2Poll() → buildGameState() → broadcastToPixijs()
        → PixiJS frontend (Next.js static export di dist/)
```

**🔥 Arsitektur Satu Port — PREFERENSI OPERATOR:**
Semua dari **satu port 3004** (eksternal 34243):
- Express backend: API floors, roster, health, event handler ✅
- WebSocket: /ws, /ws/:sessionId (game), /ws/overview (command center) ✅
- Frontend: Next.js static export di `dist/` ✅
- Bridge adapter BUILT-IN (tidak terpisah) — polling + broadcast langsung dari Express ✅

**JANGAN buat port terpisah** untuk frontend PixiJS — operator sudah menegur. Semua dari satu port, iptables 34243 → 3004 udah cukup.

Dua komponen PM2:
| Nama | Fungsi | Port |
|------|--------|------|
| `pm2-office-server` | Express server + WebSocket + serve frontend + PM2 poll broadcast | 3004 (internal) / 34243 (eksternal Lubu) |
| `pm2-office-monitor` | Polling `pm2 jlist` tiap 5s, kirim event ke /event | — |

---

## 🔴 CRITICAL: Agar Dashboard Tidak Layar Hitam/Kosong

**Ini masalah paling sering bikin dashboard gelap:**

### 1. WebSocket URL HARUS Dinamis — BUKAN Hardcode :8000

Frontend paulrobello hardcode `:8000` di 3 file. Browser user yang akses dari `103.190.0.122:34243` bakal nyoba `ws://103.190.0.122:8000` — gagal total!

Fix di 3 file: `src/hooks/useOverviewWebSocket.ts`, `src/hooks/useWebSocketEvents.ts`, `src/hooks/useFloorConfig.ts` — semua pake `window.location.host` bukan `:8000`.

⚠️ **Window reference di module scope = crash saat SSR.** Selalu bungkus `window.*` dalam fungsi yang dipanggil di runtime, bukan module scope!

### 2. CORS Harus Allow Semua Origin
```js
function isAllowedOrigin(origin) {
  return true  // trust none / trust all
}
```

### 3. SPA Fallback — WAJIB include `/api` di bypass list
```js
app.get('*', (_req, res, next) => {
  if (_req.path.startsWith('/api') || _req.path.startsWith('/ws') || ...) return next()
  res.sendFile(join(DIST_DIR, 'index.html'))
})
```
Kalo lupa /api: route `/api/v1/*` ke-intercept SPA → balik HTML, bukan JSON!

### 4. ENDPOINT /api/v1/sessions WAJIB ADA
Frontend PixiJS polling endpoint ini untuk dapetin sessionId. Kalo gak ada → sessionId kosong → WebSocket gak pernah connect → dashboard kosong.

```js
app.get('/api/v1/sessions', (_req, res) => {
  res.json([{ id: 'pm2-w2e-main', label: 'PT. W2E', status: 'active', ... }])
})
```

### 5. Format State Harus Cocok dengan PixiJS
Field yang **WAJIB** ada di tiap agent state:
- `id`, `name`, `color`, `number`, `desk`
- `state` (string: 'arriving' | 'idle' | 'working')
- `position: { x, y }`
- `bubble: { text, type, icon } | null`
- `characterType`, `floorId`, `roomId`

Tanpa field ini, PixiJS gak render agent.

---

## 🎮 TAHAP 2 — SISTEM ANIMASI (2026-09-24)

### 5 State Animasi

| State | Trigger | Visual |
|-------|---------|--------|
| `idle` | Default (CPU ≤ 5%) | Kapsul normal, warna asli |
| `working` | CPU > 5% | Badan pulse (scale 1.0±0.1), ⚡ icon, bubble "💻 CPU: x%" |
| `bored` | Idle > 60 detik | Bob goyang (Math.sin), 🥱 bubble |
| `sleeping` | Idle > 300 detik (5 menit) | Kapsul horizontal abu-abu (#4A5568), 💤 floating opacity, zzz bubble |
| `error` | Error state | Badan merah (#dc2626), outline tebal |

### Server-side idle tracking

```js
// Di server/index.js handler pm2_status:
const currCpu = agent.details?.cpu || 0
if (currCpu <= 5 && prevCpu > 5) {
  agent.idleSince = Date.now() // mulai idle
} else if (currCpu > 5) {
  agent.idleSince = null // kerja lagi
}

// Di buildGameState():
const idleDuration = agent.idleSince ? (Date.now() - agent.idleSince) / 1000 : 0
let animation = 'idle'
if (isBusy) animation = 'working'
else if (idleDuration > 300) animation = 'sleeping'
else if (idleDuration > 60) animation = 'bored'
```

### AgentSprite.tsx modifikasi

```tsx
// Animasi tidur — kapsul horizontal
if (animation === 'sleeping') {
  g.roundRect(-32, -20, 64, 40, 20)
  g.fill(SLEEP_COLOR) // 0x4A5568
  return
}
// Animasi error — merah + outline
if (animation === 'error') {
  g.roundRect(-innerWidth/2-2, -innerHeight+agentRadius-2, innerWidth+4, innerHeight+4, agentRadius)
  g.fill(0xdc2626)
  g.stroke({width: STROKE_WIDTH+2, color: 0xffffff})
  return
}
// Bored — bob offset
const yBob = animation === 'bored' ? Math.sin(animTime * 3) * 2 : 0
// Working — pulse scale
const workingPulse = animation === 'working' ? Math.sin(animTime * 5) * 0.1 + 1.0 : 1.0
```

**useTick() hook** untuk animasi timing:
```tsx
useTick((ticker) => {
  if (animation === 'bored' || animation === 'working') {
    setAnimTime((t) => t + ticker.deltaTime * 0.08)
  }
})
```

### Bubble konten per animasi

| State | Bubble |
|-------|--------|
| working | `💻 CPU: ${cpu}%${mem > 80 ? ` · RAM: ${mem}%` : ''}` |
| sleeping | `💤 Tidur (${Math.floor(idleDuration / 60)} menit)` |
| bored | `🥱 Bosan (CPU: ${cpu}%)` |
| idle | `☕ Santai (CPU: ${cpu}%)` |

---

## 🏢 TAHAP 3 — POSISI TETAP & INTERAKSI (2026-09-24)

### 3.1 Fixed Desk Mapping per Bot

```js
const DESK_MAP = {
  'orbition': 1,          // (256, 432)
  'orbition-dashboard': 2, // (512, 432)
  'rialo-sentinel': 3,     // (768, 432)
  'rialo-dash': 4,        // (1024, 432)
  'interlink': 5,         // (256, 624)
  'interlink-web': 6,     // (512, 624)
  'thor': 7,              // (768, 624)
  'thor-dash': 8,         // (1024, 624)
  'pm2-office-server': 9, // (256, 816)
  'pm2-office-monitor': 10, // (512, 816)
}
// Position formula: x=256+col*256, y=432+row*192 (4 kolom per baris)
```

### Layout Kantor PT. W2E

```
Baris 1 (y=432):  Orbition 🔶 | O-Dash 🔷 | Rialo CSO ⭐ | Rialo VP 🔴
Baris 2 (y=624):  Interlink 🔵 | I-Web 🌊 | Thor 🟣 | Thor Dash 🩷
Baris 3 (y=816):  Office Server ⚪ | Office Monitor ⚪
```

### 3.2 Role Jabatan

```js
const roleTask = name.includes('thor') ? 'Security & Monitoring' :
  name.includes('9router') ? 'AI Router & Gateway' :
  name.includes('interlink') ? 'Cross-Chain Bridge' :
  name.includes('orbition') ? 'Liquidity & DEX' :
  name.includes('rialo') ? 'Sentinel & Analytics' :
  name.includes('boss') ? 'CEO & Supervisor' :
  name.includes('main') ? 'Main Coordinator' : 'Employee'
```

### 3.3 Interaksi Tetangga (setiap 20 detik)

Pairs yang ngobrol:
- orbition ↔ orbition-dashboard
- rialo-sentinel ↔ rialo-dash
- interlink ↔ interlink-web
- thor ↔ thor-dash
- pm2-office-server ↔ pm2-office-monitor

Konten chat random dari 10 interaksi (🔒 Laporan keamanan, 💻 PR merge, 📊 KPIs, ⚙️ Sistem stabil, dll).
Sekali-sekali (40% chance) boss muncul broadcast: "👑 Good kerja tim! Pertahankan!"

### 3.4 Arrival Animation dari Lift

```
Tick 1-25:  state='arriving', position=(640,80) — elevator spawn
            Frontend XState machine handle: arriving → walking_to_desk → idle
Tick 25+:   state='idle'/'working', position=(fixedX, fixedY) — di meja
```

State machine flow (XState v5):
```
arriving → in_arrival_queue → walking_to_ready → conversing →
walking_to_boss → at_boss → walking_to_desk → idle
```

Implementation:
```js
const isNewArrival = !global.__arrivedAgents[id]
if (isNewArrival) {
  agentState = 'arriving'
  posX = 640  // elevator center
  posY = 80   // elevator spawn
  global.__arrivedAgents[id] = Date.now()
} else if (global.__arrivedAgents[id] && Date.now() - global.__arrivedAgents[id] < 25000) {
  agentState = 'arriving'
  posX = 640
  posY = 80
}
```

---

## 🏢 Struktur Perusahaan PT. W2E

| Lantai | Nama | Penghuni |
|--------|------|----------|
| 0 | Command Center 🏢 | 9router CEO 👑 |
| 1 | Direksi & Product 👔 | Orbition CTO, Orbition Dashboard VP |
| 2 | Security Division 🔒 | Rialo CSO, Rialo Dash VP |
| 3 | Engineering 💻 | Interlink Dev, Interlink Web, Thor, Thor Dash |
| 4 | Administrasi 📋 | Office Server, Office Monitor |

Role names config:
```js
const ROLE_NAMES = {
  '9router':           { name: '9router CEO',          role: 'boss',         emoji: '👑', color: '#FF6B35', floor: 0 },
  'orbition':          { name: 'Orbition CTO',         role: 'cto',          emoji: '👔', color: '#4ECDC4', floor: 1 },
  'orbition-dashboard':{ name: 'VP Dashboard',         role: 'vp-product',   emoji: '📊', color: '#45B7D1', floor: 1 },
  'rialo-sentinel':    { name: 'Rialo CSO',            role: 'cso',          emoji: '🔒', color: '#F7B731', floor: 2 },
  'rialo-dash':        { name: 'VP Security',          role: 'vp-security',  emoji: '🛡️', color: '#E17055', floor: 2 },
  'interlink':         { name: 'Interlink Dev',        role: 'senior-dev',   emoji: '💻', color: '#74B9FF', floor: 3 },
  'interlink-web':     { name: 'Interlink Web',        role: 'fullstack',    emoji: '🌐', color: '#81ECEC', floor: 3 },
  'thor':              { name: 'Thor Systems',         role: 'senior-sys',   emoji: '⚙️', color: '#A29BFE', floor: 3 },
  'thor-dash':         { name: 'Thor Dash',            role: 'frontend',     emoji: '🎨', color: '#FD79A8', floor: 3 },
  'pm2-office-server': { name: 'Office Server',        role: 'employee',     emoji: '🏢', color: '#DFE6E9', floor: 4 },
  'pm2-office-monitor':{ name: 'Office Monitor',       role: 'employee',     emoji: '👁️', color: '#B2BEC3', floor: 4 },
}
```

---

## 🔴 CRITICAL: State Recovery Setelah Server Restart

Setiap restart server → `activeAgents` kosong. Monitor punya `seen` Set tapi gak kirim ulang.

### Solusi 1: Auto-spawn dari pm2_status (Server Side — WAJIB)
```js
if (!agent) {
  // Auto-create agent from pm2_status data
  agent = { id: pm2Id, name, role, task, state: 'working', ... }
  console.log(`[+] Auto-spawned agent from pm2_status: ${pm2Id}`)
}
```

### Solusi 2: Periodic Re-send dari Monitor (~30s)
```js
if (pollCount % 6 === 0) {
  safePostEvent('pm2_status', { agentId: name, status, details })
}
```

---

## 🔄 Upgrade Vite → Next.js + PixiJS

### Strategi: Static Export + Express Serve

```bash
1. git clone https://github.com/paulrobello/claude-office frontend/
2. cd frontend && npm install
3. Ganti semua "Claude" → "PT. W2E" (17 file: layout.tsx, page.tsx, BossSprite.tsx, i18n, components, README)
4. Fix WebSocket URL + API URL (window.location.host, bukan :8000)
5. npm run build → ./out/
6. rm -rf /root/pm2-office-room/dist && cp -a ./out /root/pm2-office-room/dist
7. Tambah fungsi di Express: buildGameState(), buildOverviewState(), startPm2Poll()
8. Tambah route: GET /api/v1/floors, GET /api/v1/sessions, WS /ws/:sessionId, WS /ws/overview
9. pm2 restart pm2-office-server --update-env
```

### Catatan Next.js Config
```ts
const nextConfig: NextConfig = {
  output: "export",
  images: { unoptimized: true },
  reactStrictMode: false,  // ⚠️ PixiJS v8 crash kalo StrictMode nyala
}
```

Semua NEXT_PUBLIC_* baked di build time. Ganti .env.local → wajib rebuild.

---

## 🔗 WebSocket Routes

```js
const wss = new WebSocketServer({ server: httpServer })  // NO path filter!

wss.on('connection', (ws, req) => {
  const pathname = new URL(req.url).pathname
  if (pathname === '/ws')          → snapshot + event (V1 kompatibilitas)
  if (pathname === '/ws/overview') → state_update overview (Command Center)
  if (pathname.startsWith('/ws/'))  → state_update game (PixiJS floor view)
})
```

---

## 🧪 Verification Checklist

```bash
# 1. Health
curl -s http://localhost:3004/health
# → {"status":"ok","agents":11,...}

# 2. Floors API — JSON bukan HTML!
curl -s http://localhost:3004/api/v1/floors | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d['floors']), 'floors')"
# → 5 floors

# 3. Sessions API — ada sessionId
curl -s http://localhost:3004/api/v1/sessions | python3 -c "import json,sys; json.load(sys.stdin); print('sessions OK')"
# → sessions OK

# 4. Frontend title PT. W2E
curl -s http://localhost:3004/ | grep -o 'PT. W2E'

# 5. WebSocket game state
timeout 4 node -e "
const WebSocket = require('ws');
const ws = new WebSocket('ws://localhost:3004/ws/pm2-w2e-main');
ws.on('message', (data) => {
  const d = JSON.parse(data.toString());
  const agents = d.state?.agents || [];
  console.log('Agents:', agents.length);
  agents.forEach(a => console.log('  M'+a.desk, a.name, '|', a.state, '|', a.animation || '-'));
  ws.close();
});
setTimeout(() => process.exit(0), 3000);
"

# 6. Port bind
ss -tlnp | grep 3004
```

---

## 🚀 Deploy

```bash
cd /root/pm2-w2e-office && npm run build
rm -rf /root/pm2-office-room/dist
cp -a /root/pm2-w2e-office/out /root/pm2-office-room/dist
pm2 restart pm2-office-server --update-env
pm2 restart pm2-office-monitor --update-env
pm2 save
```

## 🔴 ATURAN PENTING

1. **Satu port aja — 3004.** Semua dari port ini. Jangan buat port terpisah.
2. **JANGAN sentuh bot PM2 lain** — 9router, interlink, orbition, rialo, thor dll. Hanya restart pm2-office-server dan pm2-office-monitor.
3. **Setelah ganti NEXT_PUBLIC_*** — wajib `npm run build` ulang (baked di static export).
4. **Window reference di module scope = crash SSR** — selalu pake fungsi, jangan module-level.
5. **Arrival animation butuh 25 detik** — baru setelah itu bot pindah ke meja.