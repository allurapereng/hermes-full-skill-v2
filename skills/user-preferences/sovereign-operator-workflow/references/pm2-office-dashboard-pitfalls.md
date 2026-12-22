# PM2 Office Dashboard — Pitfalls & Architecture

## Session Flow (pixiJS frontend — @pixi/react, Canvas 2D)

1. Page loads → `useSessions()` calls `GET /api/v1/sessions` every 5s
2. If sessions return → auto-selects session with highest `eventCount` & `status: "active"`
3. `sessionId` is set → `useWebSocketEvents` creates `WebSocketController`
4. Controller connects to `ws://{host}/ws/{sessionId}`
5. Server sends `{ type: "state_update", state: GameState }` every 5s
6. `reconcileState()` diffs agents, spawns at desks, reconciles office state

## Why Dashboard Shows DISCONNECTED / Empty

### FAIL 1: No `/api/v1/sessions` endpoint
- Frontend polls this every 5s
- No endpoint → empty array → `sessionId = ""` → WS never connects
- **Fix:** Add fake endpoint returning array with at least one session having `status: "active"` + high `eventCount`

### FAIL 2: Wrong Agent data format
`interface Agent` requires: `id`, `color` (string hex), `number` (integer), `state` (string), `desk` (number | null), `bubble` (BubbleContent | null), `currentTask`, `position`, `characterType`
- If `color` or `number` missing → PixiJS silently skips agent
- Don't send flat strings for state — PixiJS expects `"idle"` | `"working"`

### FAIL 3: Hardcoded port 8000
- `api.ts` has `API_BASE = "http://localhost:8000"`
- `useOverviewWebSocket.ts` has `ws://hostname:8000`
- `useWebSocketEvents.ts` has `ws://hostname:8000`
- Server runs on 3004 → CORS + connection failure
- **Fix:** Use `window.location.host` at runtime

### FAIL 4: ALLOWED_ORIGINS blocks external IP
- Set only has `localhost:3333-3335`
- Access via NAT IP (e.g. 103.190.0.122:34243) → 403 Forbidden
- **Fix:** `isAllowedOrigin()` should return true for all, or add external IP

### FAIL 5: SPA fallback eats API routes
- `app.get('*', ...)` catches `/api/v1/floors` if defined after it
- API routes return HTML instead of JSON
- **Fix:** Define API routes BEFORE static fallback; add `/api` to bypass list

### FAIL 6: NEXT_PUBLIC_* env var baked permanently (THE BIG ONE)
- `NEXT_PUBLIC_WS_URL=ws://localhost:3004` di `.env.local` — nilainya **dibakar permanen** di JS bundle saat `npm run build`
- Browser dari IP publik nyoba `ws://localhost:3004` di **komputer user sendiri** → gagal → DISCONNECTED
- Ganti value di `.env.local` aja TIDAK cukup — harus rebuild + salin ulang ke dist/
- **Fix:** Kosongin atau hapus `NEXT_PUBLIC_WS_URL` dari `.env`, biar kode fallback ke `window.location.host`:
  ```js
  const wsUrl = process.env.NEXT_PUBLIC_WS_URL || `${wsScheme}://${window.location.host}`;
  ```

## Agent Animation State Mapping (Tahap 2)

PM2 Condition → PixiJS fields:

```
CPU <= 5% idling < 1min:  state="idle",    anim="idle",      bubble="☕ Santai (CPU: 0%)"
CPU <= 5% idling 1-5min:  state="bored",   anim="bored",     bubble="🥱 Bosan" + badan goyang bob
CPU <= 5% idling > 5min:  state="sleeping",anim="sleeping",  bubble="💤 Tidur (5 menit)" + horizontal capsule + 💤 floating
CPU > 5%:                 state="working",  anim="working",   bubble="💻 CPU: X%" + pulse scale + ⚡ icon
Error/restart:             state="error",   anim="error",     bubble=merah + outline tebal
```

Server auto-creates agent on `pm2_status` when agent missing (e.g. after restart), tracks `idleSince` timestamp.

## AgentSprite Animation System (@pixi/react Graphics)

Karakter **bukan sprite sheet** — digambar manual pake `pixiGraphics drawCallback`:

```tsx
// AgentSprite.tsx — capsule 48x80px, digambar pake Graphics
function drawAgent(g, color, animation, bobOffset) {
  if (animation === 'sleeping') {
    // Capsule horizontal, warna abu-abu
  } else if (animation === 'error') {
    // Badan merah, stroke lebih tebal
  } else {
    // Normal, dengan yBob kalo 'bored'
  }
}

// Animasi hidup pake useTick
useTick(ticker => {
  if (anim === 'bored') setAnimTime(t => t + ticker.deltaTime * 0.08);
});
// bobOffset = Math.sin(animTime * 3) * 2
// sleepZ = Math.sin(animTime * 2) * 0.3 + 0.7
// workingPulse = Math.sin(animTime * 5) * 0.1 + 1.0
```

Bubble muncul di `pixiContainer y={-93} x={45}` — digambar pake `drawBubble()` + icon badge + text.