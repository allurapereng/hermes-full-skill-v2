# Lab idor-lab + pembersihan

Tiga user, token statis, dua koleksi objek. Middleware `auth()` hanya memetakan token → `uid` dan
menolak yang kosong; `{id}` di path **tidak** pernah dibandingkan dengan `uid`. Jadi `/api/me`
benar (selalu milik token) sementara `/api/users/{id}/profile` dan `/api/orders/{id}` bocor penuh,
termasuk `PUT`. Port `8893`.

```bash
mkdir -p ~/.hermes/labs/idor-lab && cd ~/.hermes/labs/idor-lab
cat > server.js <<'JS'
'use strict';
const http = require('http');
const USERS = {
  1: { id: 1, username: 'alice', name: 'Alice Prameswari', email: 'alice@lab.local', role: 'customer', balance: 1250000, nik: '3201010101900001' },
  2: { id: 2, username: 'budi',  name: 'Budi Santoso',     email: 'budi@lab.local',  role: 'customer', balance: 8750000, nik: '3201010101910002' },
  3: { id: 3, username: 'citra', name: 'Citra Halimah',    email: 'citra@lab.local', role: 'admin',    balance: 42000000, nik: '3201010101920003' },
};
const ORDERS = {
  1001: { id: 1001, owner: 1, item: 'Kopi Arabika 250g', qty: 1, total: 89000,  status: 'shipped', address: 'Jl. Melati 4, Bandung' },
  1002: { id: 1002, owner: 2, item: 'Headset Studio Pro', qty: 1, total: 1450000, status: 'packing', address: 'Jl. Kenanga 17, Jakarta' },
  1003: { id: 1003, owner: 3, item: 'Monitor 27" 4K',     qty: 2, total: 9800000, status: 'paid',    address: 'Jl. Cendana 9, Surabaya' },
};
const TOKENS = { 'tok-alice-111': 1, 'tok-budi-222': 2, 'tok-citra-333': 3 };
const send = (res, c, b) => { const j = JSON.stringify(b); res.writeHead(c, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(j) }); res.end(j); };
function auth(req, res) {
  const m = /^Bearer\s+(.+)$/i.exec((req.headers.authorization || '').trim());
  if (!m) { send(res, 401, { error: 'missing_token' }); return null; }
  const uid = TOKENS[m[1].trim()];
  if (!uid) { send(res, 401, { error: 'invalid_token' }); return null; }
  return uid;                                   // <-- hanya ini. tanpa cek pemilik.
}
const body = req => new Promise(r => { let d = ''; req.on('data', c => d += c); req.on('end', () => { try { r(JSON.parse(d || '{}')); } catch { r(null); } }); });
http.createServer(async (req, res) => {
  const p = new URL(req.url, 'http://x').pathname; let m;
  if (p === '/health') return send(res, 200, { ok: true, users: 3, orders: 3 });
  if (p === '/api/me') { const u = auth(req, res); return u && send(res, 200, { viewer: u, profile: USERS[u] }); }
  if ((m = /^\/api\/users\/(\d+)\/profile$/.exec(p))) {
    const u = auth(req, res); if (!u) return; const t = USERS[m[1]];
    if (!t) return send(res, 404, { error: 'user_not_found', id: +m[1] });
    if (req.method === 'GET') return send(res, 200, { viewer: u, profile: t });
    if (req.method === 'PUT') { const b = await body(req); if (!b) return send(res, 400, { error: 'bad_json' });
      for (const k of ['name', 'email', 'address', 'role']) if (typeof b[k] === 'string') t[k] = b[k];
      return send(res, 200, { viewer: u, updated: t }); }
  }
  if ((m = /^\/api\/orders\/(\d+)$/.exec(p))) {
    const u = auth(req, res); if (!u) return; const o = ORDERS[m[1]];
    if (!o) return send(res, 404, { error: 'order_not_found', id: +m[1] });
    if (req.method === 'GET') return send(res, 200, { viewer: u, order: o, owner_is_viewer: o.owner === u });
    if (req.method === 'PUT') { const b = await body(req); if (!b) return send(res, 400, { error: 'bad_json' });
      if (typeof b.status === 'string') o.status = b.status;
      return send(res, 200, { viewer: u, updated: o }); }
  }
  send(res, 404, { error: 'not_found' });
}).listen(8893, '0.0.0.0', () => console.log('idor-lab :8893'));
JS
cat > Dockerfile <<'D'
FROM node:20-alpine
WORKDIR /app
COPY server.js .
EXPOSE 8893
CMD ["node", "server.js"]
D
docker build -t idor-lab:1 .
docker rm -f idor-lab 2>/dev/null
docker run -d --name idor-lab -p 8893:8893 idor-lab:1
sleep 2; curl -s http://127.0.0.1:8893/health
```

Token: `tok-alice-111` (uid 1), `tok-budi-222` (uid 2), `tok-citra-333` (uid 3, admin).
State di memori — `docker restart idor-lab` mengembalikan data ke seed.

Bersihkan: `docker rm -f idor-lab && docker rmi idor-lab:1`.
