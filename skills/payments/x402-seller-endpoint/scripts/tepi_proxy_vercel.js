// tepi_proxy_vercel.js — PROXY TEPI kanonik untuk Vercel (Node serverless, tanpa dependensi).
// Simpan sebagai <proyek>/api/proxy.js. Dua tugasnya:
//   1. menambahkan header `WWW-Authenticate` (challenge MPP) pada balasan 402 — karena PHP di
//      LiteSpeed/DomaiNesia menaikkan 402 -> 401 begitu header itu dikirim dari skrip;
//   2. membiarkan /openapi.json disajikan sebagai berkas STATIS (jangan lewat rewrite!) — registry
//      menilai spec dari penempatannya, dan catch-all rewrite pernah membuat validator menjawab
//      'no OpenAPI spec at this origin'.
const ASAL = "https://data-bot.my.id";   // origin backend
// REALM cuma CADANGAN. Realm MPP wajib sama dengan host yang DIPANGGIL agen; kalau meleset, registrasi
// MPPScan gagal TOTAL dengan REALM_MISMATCH (fatal, berhenti di endpoint pertama). Karena itu realm dibaca
// dari `req.headers.host` saat permintaan masuk — konstanta ini hanya dipakai bila host tak terbaca.
const REALM = "data-bot.my.id";
const BUANG = new Set([
  "host", "connection", "content-length", "accept-encoding", "transfer-encoding",
  "x-forwarded-for", "x-forwarded-host", "x-forwarded-proto", "x-vercel-id",
  "x-vercel-forwarded-for", "x-real-ip", "forwarded", "expect",
]);

export default async function handler(req, res) {
  const jalur = (req.query.jalur || "").toString();
  const sisa = { ...req.query };
  delete sisa.jalur;
  const qs = new URLSearchParams(sisa).toString();
  const target = ASAL + "/" + jalur + (qs ? "?" + qs : "");

  const h = {};
  for (const [k, v] of Object.entries(req.headers)) {
    if (!BUANG.has(k.toLowerCase())) h[k] = Array.isArray(v) ? v.join(",") : v;
  }
  h["user-agent"] = "mpp-front-vercel/1.0";

  let r;
  try {
    r = await fetch(target, { method: req.method, headers: h, redirect: "manual" });
  } catch (e) {
    res.status(502).json({ tepi: "mpp-front-vercel", galat: String(e), target });
    return;
  }

  const buf = Buffer.from(await r.arrayBuffer());
  r.headers.forEach((v, k) => {
    if (!BUANG.has(k.toLowerCase())) res.setHeader(k, v);
  });
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Expose-Headers",
    "WWW-Authenticate, PAYMENT-REQUIRED, X-PAYMENT-RESPONSE, X-402-Facilitator");
  if (r.status === 402) {
    // id + expires WAJIB: tanpanya audit MPPScan menandai MPP_CHALLENGE_ID_MISSING / _EXPIRES_MISSING untuk
    // SETIAP endpoint (menambah keduanya menurunkan temuan 6 kode × 16 → 4 kode × 16, terukur).
    // `request` SENGAJA tidak diisi: itu kuotasi yang bisa dibayar dan pelunasan MPP belum ada —
    // MPP_CHALLENGE_REQUEST_MISSING yang tersisa itu penanda jujur, bukan cacat yang perlu ditutup.
    const realm = req.headers.host || REALM;
    const id = "chg_" + crypto.randomUUID();
    const expires = new Date(Date.now() + 300000).toISOString();
    res.setHeader("WWW-Authenticate",
      'Payment id="' + id + '", realm="' + realm + '", method="tempo", intent="charge", expires="' + expires + '"');
  }
  res.status(r.status).send(buf);
}

export const config = { api: { bodyParser: false } };

// vercel.json pendamping — HANYA prefix yang butuh proxy; sisanya biarkan statis:
// { "rewrites": [
//   { "source": "/x402/:p*",        "destination": "/api/proxy?jalur=x402/:p*" },
//   { "source": "/.well-known/:p*", "destination": "/api/proxy?jalur=.well-known/:p*" } ] }
