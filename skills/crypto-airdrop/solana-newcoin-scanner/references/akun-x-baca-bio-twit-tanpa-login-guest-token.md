# Akun X: baca bio + twit TANPA login (guest token) — jalur yang TERBUKTI

## Akun X: baca bio + twit TANPA login (guest token) — jalur yang TERBUKTI

Semua jalur "gratis" lain MATI dari VPS ini (jangan diulang): nitter.net 410, xcancel 451
"service is suspended", lightbrd 403 Cloudflare, nitter.tiekoetter bot-check, twiiit.com
bot-check, syndication.twitter.com 429, rsshub 302/503, api.vxtwitter 403, DuckDuckGo html
202, rss-bridge.org 500. Yang BEKERJA: `app/x_api.py`.

1. `POST https://api.twitter.com/1.1/guest/activate.json` + Bearer publik klien web -> `guest_token`.
2. `GET https://twitter.com/i/api/graphql/<qid>/UserByScreenName?variables={"screen_name":H}`
   -> `data.user.result.rest_id` (+ `legacy.description`, `followers_count`, `statuses_count`).
3. `GET .../graphql/<qid>/UserTweets?variables={"userId":RID,"count":40,...}` -> `legacy.full_text`.

- **qid tidak harus tepat** — X merutekan dari nama operasi; pakai satu qid tetap dan simpan di konstanta.
- Token guest punya kuota per-IP: cache token (~25 menit), cache hasil per-handle (~30 menit),
  dan pasang anggaran/menit. Kalau 401/403 -> paksa token baru, jangan mengulang tanpa henti.
- **X menutup timeline tamu untuk akun berswit sedikit** -> balasan berisi
  `TimelineTerminateTimeline` dengan 0 entri. Itu "TIDAK TERBACA", bukan "CA tidak ada".
  Akun besar (recycle/peniruan) justru terbaca. Jadi `x_ca_twit` harus TRI-state:
  True / False / None, dan None WAJIB ditulis apa adanya di notif ("twit tak terbaca").
- Rangkaian akun yang membaca CA = bukti akun itu milik proyek. Bio lebih sering memuat CA
  daripada twit, jadi cek **bio dulu** (satu permintaan fxtwitter), twit hanya kalau bio kosong.

