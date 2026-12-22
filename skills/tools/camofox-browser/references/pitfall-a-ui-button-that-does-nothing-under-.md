## Pitfall: a UI button that does nothing under automation (no click handler fires)
- Terbukti di WhiteBIT `/settings/api-keys/new`: tombol "Confirm" (data-testid=confirmButton) —
  diklik via `/click` (ref atau selector) DAN via JS `.click()` → **nol network, nol navigasi, nol
  modal**. Bukan masalah visibilitas (Playwright klik sukses). Handler app-nya kemungkinan butuh
  event yang tak dihasilkan / form-state internal tak sinkron.
- **Workaround:** jangan lawan UI-nya — balikkan ke API-nya. Baca endpoint dari bundle (`_nuxt`,
  grep `url:`), lalu replay dari page context: `fetch('https://<api-host><path>', {credentials:'include',
  headers:{'x-xsrf-token': <XSRF-TOKEN cookie>, 'content-type':'application/json'}, method, body})`.
  Endpoint web biasanya beda host dari REST API (WhiteBIT: `internal.whitebit.com/v2/*`, bukan
  `whitebit.com/api/v4/*`) dan pakai session cookie + `X-XSRF-TOKEN` (Laravel).
- Ambil endpoint via `performance.getEntriesByType('resource')` di page (lihat XHR yang app panggil sendiri).

