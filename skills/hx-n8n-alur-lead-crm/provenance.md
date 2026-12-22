# Provenance

- Sumber verbatim: `https://n8n.io/workflows` — diambil 2026-12-19T22:39Z, HTTP 200, snapshot
  `~/.hermes/staging/skillforge/evidence/n8n-io-workflows.html`, sha256
  `8ef77293172a1fbd0b100434adfa2207881a36f8ab4f7556a250ab13e74a1acd` (1 268 428 byte).
- Templat yang jadi acuan bentuk: `https://n8n.io/workflows/10640-scrape-google-maps-business-leads-with-apify-gpt-4-email-extraction/`
  (id 10640). Fetch JSON (host lain, dicatat terpisah): `https://api.n8n.io/api/templates/workflows/10640`.
- Lisensi n8n: Sustainable Use License (fair-code) untuk engine; templat di katalog berlisensi
  " sebagaimana dibagikan pembuat" (mayoritas bebas dipakai ulang, beberapa `price` > 0 = berbayar).
- Lisensi berkas skill ini: MIT.
- Yang diubah dari sumber: rantai 11 node templat Apify/Sheets/Telegram/OpenAI dipangkas jadi 5 node
  (trigger, HTTP sumber, Code, Set, HTTP CRM); URL sumber & tujuan diganti stub lokal; node LangChain
  dibuang. Tidak ada kunci API yang disalin.
- Batas klaim: bukti hanya untuk rantai minimal + dua stub, bukan untuk kredensial Apify/HubSpot asli.
