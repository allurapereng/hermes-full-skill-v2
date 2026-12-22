# Dork & query pencarian templat n8n

Situs: `https://n8n.io/workflows` (katalog) · API: `https://api.n8n.io/api/templates/search`.

## Lewat UI/Google
1. `site:n8n.io/workflows "google maps" leads crm`
2. `site:n8n.io/workflows lead scrape airtable`
3. `site:n8n.io/workflows "http request" webhook lead`
4. `site:n8n.io/workflows apify leads "google sheets"`
5. `site:n8n.io/workflows hubspot "form" lead`

## Lewat API (halaman 1–3 saja, 1 rps)
6. `/templates/search?page=1&rows=40&search=leads` — saring `price` kosong (gratis)
7. `...&search=lead%20crm`
8. `...&search=google%20maps%20leads`
9. `...&search=scrape%20crm`
10. `...&search=webhook%20lead`

## Saring hasil sebelum dipakai
11. Hitung node: `curl -s .../workflows/<id> | jq '.workflow.workflow.nodes|length'`
12. Tolak templat dengan node berbayar (`@n8n/n8n-nodes-langchain.*` butuh kunci) bila tujuannya offline.
13. Pilih yang punya pasangan sumber→tujuan eksplisit (HTTP/Sheets/Airtable), bukan sekadar Telegram bot.
14. Cek `price` di hasil search; templat berbayar tetap bisa dibaca tetapi tanpa JSON.
15. Simpan `id` + slug untuk sitasi; jangan menyalin seluruh deskripsi marketing.
