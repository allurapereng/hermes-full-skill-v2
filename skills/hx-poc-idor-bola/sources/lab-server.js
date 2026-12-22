// idor-lab — intentionally vulnerable REST API (BOLA/IDOR)
// Bug: auth middleware hanya memeriksa keberadaan token, tidak memeriksa
//      kepemilikan resource pada {id} di path. Siapa pun yang login bisa
//      membaca DAN mengubah resource milik user lain.
'use strict';
const http = require('http');

const USERS = {
  1: { id: 1, username: 'alice', name: 'Alice Prameswari', email: 'alice@lab.local', role: 'customer', balance: 1250000, nik: '3201010101900001' },
  2: { id: 2, username: 'budi',  name: 'Budi Santoso',     email: 'budi@lab.local',  role: 'customer', balance: 8750000, nik: '3201010101910002' },
  3: { id: 3, username: 'citra', name: 'Citra Halimah',    email: 'citra@lab.local', role: 'admin',    balance: 42000000, nik: '3201010101920003' },
};

const ORDERS = {
  1001: { id: 1001, owner: 1, item: 'Kopi Arabika 250g', qty: 1, total: 89000,  status: 'shipped',  address: 'Jl. Melati 4, Bandung' },
  1002: { id: 1002, owner: 2, item: 'Headset Studio Pro', qty: 1, total: 1450000, status: 'packing', address: 'Jl. Kenanga 17, Jakarta' },
  1003: { id: 1003, owner: 3, item: 'Monitor 27" 4K',     qty: 2, total: 9800000, status: 'paid',    address: 'Jl. Cendana 9, Surabaya' },
};

// token statis -> userId
const TOKENS = { 'tok-alice-111': 1, 'tok-budi-222': 2, 'tok-citra-333': 3 };

function send(res, code, body) {
  const json = JSON.stringify(body);
  res.writeHead(code, {
    'content-type': 'application/json; charset=utf-8',
    'content-length': Buffer.byteLength(json),
    'x-lab': 'idor-lab',
  });
  res.end(json);
}

// SATU-SATUNYA pemeriksaan: token ada dan dikenal. Tidak ada cek kepemilikan.
function auth(req, res) {
  const h = req.headers['authorization'] || '';
  const m = /^Bearer\s+(.+)$/i.exec(h.trim());
  if (!m) { send(res, 401, { error: 'missing_token', hint: 'Authorization: Bearer <token>' }); return null; }
  const uid = TOKENS[m[1].trim()];
  if (!uid) { send(res, 401, { error: 'invalid_token' }); return null; }
  return uid;
}

function body(req) {
  return new Promise((resolve) => {
    let raw = '';
    req.on('data', (c) => { raw += c; if (raw.length > 1e5) req.destroy(); });
    req.on('end', () => {
      if (!raw) return resolve({});
      try { resolve(JSON.parse(raw)); } catch { resolve(null); }
    });
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  const p = url.pathname;

  if (p === '/health') return send(res, 200, { ok: true, users: 3, orders: 3 });

  // --- endpoint yang benar: selalu resource milik token ---
  if (p === '/api/me' && req.method === 'GET') {
    const uid = auth(req, res); if (!uid) return;
    return send(res, 200, { viewer: uid, profile: USERS[uid] });
  }

  let m;
  // --- BOLA: {id} bebas, tidak dibandingkan dengan uid ---
  if ((m = /^\/api\/users\/(\d+)\/profile$/.exec(p))) {
    const uid = auth(req, res); if (!uid) return;
    const target = USERS[m[1]];
    if (!target) return send(res, 404, { error: 'user_not_found', id: Number(m[1]) });

    if (req.method === 'GET') return send(res, 200, { viewer: uid, profile: target });

    if (req.method === 'PUT' || req.method === 'PATCH') {
      const b = await body(req);
      if (b === null) return send(res, 400, { error: 'bad_json' });
      for (const k of ['name', 'email', 'address', 'role']) {
        if (typeof b[k] === 'string') target[k] = b[k];
      }
      return send(res, 200, { viewer: uid, updated: target, note: 'write lintas user tanpa cek owner' });
    }
    return send(res, 405, { error: 'method_not_allowed' });
  }

  if ((m = /^\/api\/orders\/(\d+)$/.exec(p))) {
    const uid = auth(req, res); if (!uid) return;
    const o = ORDERS[m[1]];
    if (!o) return send(res, 404, { error: 'order_not_found', id: Number(m[1]) });

    if (req.method === 'GET') return send(res, 200, { viewer: uid, order: o, owner_is_viewer: o.owner === uid });

    if (req.method === 'PUT' || req.method === 'PATCH') {
      const b = await body(req);
      if (b === null) return send(res, 400, { error: 'bad_json' });
      if (typeof b.status === 'string') o.status = b.status;
      if (typeof b.address === 'string') o.address = b.address;
      if (Number.isFinite(b.qty)) o.qty = b.qty;
      return send(res, 200, { viewer: uid, updated: o });
    }
    return send(res, 405, { error: 'method_not_allowed' });
  }

  if (p === '/api/users' && req.method === 'GET') {
    const uid = auth(req, res); if (!uid) return;
    return send(res, 200, { viewer: uid, users: Object.values(USERS).map(({ nik, ...r }) => r) });
  }

  return send(res, 404, { error: 'not_found', path: p });
});

server.listen(8893, '0.0.0.0', () => console.log('idor-lab on :8893'));
