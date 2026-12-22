// NET RECORDER — sadap fetch + XHR, hasil bisa dicopy/di-download.
// Tempel di console: service worker extension (chrome://extensions → "service worker")
// DAN/ATAU popup/halaman web target (klik kanan → Inspect).
// Chrome mungkin minta ketik: allow pasting  (Enter) sekali sebelum paste.
//
// Pemakaian operator:
//   1) paste script ini → muncul banner hijau
//   2) jalankan alur yang mau direkam (signup, OTP, claim, dll) pelan-pelan
//   3) NET_SUMMARY()          → lihat daftar ringkas per request
//   4) copy(NET_DUMP())       → Enter → keluar "undefined" (NORMAL) → Ctrl+V ke chat
//   5) clipboard diblok? → NET_DOWNLOAD()  (file JSON ke folder Downloads)
//   6) kepanjangan? kirim yang penting doang:
//      copy(JSON.stringify(window.__NET_REC.filter(e=>e.flag),null,1))
//
// Ganti FILTER di bawah kalau target bukan Supabase/auth flow.
(() => {
  if (window.__NET_REC && window.__NET_REC.__alive) { console.log('recorder sudah aktif, skip'); return; }
  window.__NET_REC = []; window.__NET_REC.__alive = true;
  const MAX = 20000;
  // regex "menarik" — sesuaikan per target
  const FILTER = /signup|token|otp|verif|rpc|captcha|mission|claim|checkin|zap|referral|access_code|authorize|leaderboard|prompt/i;
  const t = () => new Date().toISOString().slice(11, 23);
  const shrink = s => typeof s === 'string' && s.length > MAX ? s.slice(0, MAX) + '...[POTONG]' : s;

  // --- sadap fetch ---
  const of = window.fetch.bind(window);
  window.fetch = async (u, o = {}) => {
    const url = typeof u === 'string' ? u : (u && u.url) || String(u);
    const e = { via: 'fetch', t: t(), url, method: (o.method || 'GET').toUpperCase(),
      reqH: o.headers ? Object.fromEntries(new Headers(o.headers).entries()) : {},
      reqB: typeof o.body === 'string' ? shrink(o.body) : null };
    let res;
    try { res = await of(u, o); } catch (err) { e.err = String(err); window.__NET_REC.push(e); throw err; }
    try { const c = res.clone(); e.status = res.status; e.resB = shrink(await c.text());
      e.resH = Object.fromEntries(res.headers.entries()); } catch { }
    if (FILTER.test(url) || (e.resB && /captcha|error|token|zap|invalid/i.test(e.resB))) {
      e.flag = true; console.log('%c⚡ ' + e.method + ' ' + url.split('/').slice(3, 5).join('/') + ' → ' + e.status, 'color:#ffcc00;font-weight:bold', e);
    }
    window.__NET_REC.push(e); return res;
  };

  // --- sadap XHR ---
  const OO = XMLHttpRequest.prototype.open, OS = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (m, u) { this.__m = m; this.__u = u; return OO.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function (b) {
    const e = { via: 'xhr', t: t(), url: this.__u, method: String(this.__m).toUpperCase(), reqB: typeof b === 'string' ? shrink(b) : null };
    this.addEventListener('loadend', () => { e.status = this.status; try { e.resB = shrink(this.responseText); } catch { }
      if (FILTER.test(e.url || '')) { e.flag = true; console.log('%c⚡ ' + e.url.split('/').slice(3, 5).join('/') + ' → ' + e.status, 'color:#ffcc00', e); }
      window.__NET_REC.push(e); });
    return OS.apply(this, arguments);
  };

  // --- alat buat operator ---
  window.NET_DUMP = () => { const s = JSON.stringify(window.__NET_REC, null, 1); console.log('total rekaman:', window.__NET_REC.length, '| panjang char:', s.length); return s; };
  window.NET_SUMMARY = () => console.table(window.__NET_REC.map(e => ({ t: e.t, url: (e.url || '').replace('https://','').slice(0, 70), st: e.status, flag: e.flag ? '⚡' : '' })));
  window.NET_DOWNLOAD = () => { const b = new Blob([NET_DUMP()], { type: 'text/plain' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'net-dump.json'; a.click(); };
  console.log('%c🎙 NET RECORDER AKTIF — jalankan alurnya. Setelah selesai: NET_SUMMARY() lalu copy(NET_DUMP()) → paste ke chat', 'color:#0f0;font-size:14px');
})();
