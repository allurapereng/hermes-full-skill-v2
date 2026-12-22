## CF bukan blocker tunggal: lapis kedua Akamai Bot Manager di subdomain API
- `www` bisa lolos (CF) tapi API host (mis. `a-pc.tapbit.com`) berdiri sendiri di belakang **Akamai Bot Manager**
  (`Access Denied`, `errors.edgesuite.net`, ref `#18.<hex>`). Camoufox TIDAK selalu menembusnya: cek cookie `_abck` —
  nilai `~-1~` = sensor BELUM tervalidasi (butuh `~0~`). Bila `_abck` tetap `~-1~`, nav/in-page fetch/curl semuanya 403.
- CORS: API bisa balas `Access-Control-Allow-Origin` absen → `fetch` cross-origin `NetworkError` walau request terkirim
  (`mode:'no-cors'` → opaque). Bukti "app memanggil API" saja tidak berarti call-nya sukses (data bisa SSR).
- CF path-scoped: `/en/**` kena challenge tapi `/support/` (WordPress) bisa 200 via curl → enumerasi per-path.
- Burst eval/fetch (mis. loop 12 fetch) memicu CF eskalasi dari pass → managed challenge persisten (>3 mnt, `cf_clearance` tak kembali).
  Spasi 3-4 dtk & backoff lama; siapkan transport cadangan (jina) sebelum memboroskan kuota browser.

