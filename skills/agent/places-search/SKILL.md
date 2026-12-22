---
name: places-search
description: 'Use when find, compare, and share details on physical.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Places

## When to Use

- The user asks for restaurants, cafes, hotels, parks, shops, or local services nearby or in a given area.
- The user wants a comparison or recommendation of physical places, optionally with a map.
- The user needs to identify a place from a photo plus frames and GPS.

Use `browser.search` for all place discovery and name/address lookup. Run
`places <command>` through `muse.exec` for richer details and photo-based place
detection. Never load or search for a `places` tool namespace. If a search
comes back empty or weak, refine the `browser.search` query per the rules
below. Print CLI JSON to stdout for you to read, not to show the user. Use
`--help` when needed. No sign-in is required.

- Bukan untuk: arah/turn-by-turn, estimasi jarak/waktu tempuh, atau navigasi; bukan untuk belanja produk online (pakai `shopping`); bukan untuk reservasi meja/kamar (pakai `opentable` atau `booking`).

## Alur kerja

1. `browser.search` dengan intent lengkap (kategori/venue, area, radius, preferensi ranking) dalam satu panggilan per area.
2. Nilai set hasil: buang yang salah kategori/area; bila lemah, ulangi dengan nama venue persis atau subtipe lebih sempit.
3. `places details` hanya untuk `place_id` numerik yang dikembalikan search; batch beberapa id + `--motivation`.
4. Bila ada id + koordinat, buat satu widget `local_map` lewat `widget.create`.
5. Tulis 2-3 nama dalam bentuk `**Name**, alasan singkat`; kirim satu pesan; buat map tanpa menarasikannya.

## Common flows

### Find places

Use `browser.search` for standing places people can visit or reference on a
map: restaurants, cafes, bars, hotels, parks, trails, attractions, shops, and
local services. A follow-up like "anything cheaper?" or "Italian instead?"
refines the preceding search.

- Put the complete user intent in `primary_query.query`. Include the place
  category or venue name, area, radius, and ranking preference in natural
  language. For example, search for "best sushi restaurants in San Francisco
  within five miles", not just "sushi".
- Preserve "near me" or "nearby" in the query when that is what the user asked so
  that device location is used; never invent or guess a location.
- One call covers one area. When the user names multiple cities or
  neighborhoods, run a separate call for each and cover each in the answer.
- For category discovery, include the category and area in the query. For a
  named venue, include its exact name and enough area context to disambiguate
  it.
- For "best," trending, insider, or nuanced requests, use the web evidence and
  place results returned together by `browser.search`. Ground every named venue
  in a returned result.
- When comparable `avg_rating` values from `places details` are available for
  every shortlisted place, order them highest first but never print the rating.
  Otherwise order by relevance to the user's constraints.
- Avoid showing permanently or temporarily closed places unless specifically
  asked for.
- Judge the returned result set rather than following rank blindly. Set aside
  wrong-category or wrong-area results. If the set is weak, retry with an exact
  venue name, a narrower subtype, or clearer area language.

### Get richer details

- `places details` takes numeric place IDs only. It cannot search by name or
  address; use `browser.search` for that.
- Call `places details` only when `browser.search` explicitly returns an all-digit
  `place_id` for that result. Never derive an ID from a venue name or URL.
- Prefer the `browser.search` response when it already contains enough detail. Use
  `places details` for richer or fresher hours, prices, photos, reviews, and
  offerings.
- If `browser.search` returns no numeric ID, retry once with the exact venue
  name and area. If that still returns no ID, answer from cited search evidence
  without details or a map.
- Batch several IDs into one call when comparing places. Pass `--motivation`
  with the user's intent so quotes and photos are ranked for it.
- `places details` returns `{"<place_id>": {"details": {…, "rating":
  {"avg_rating", "num_rating"}}}}`, keyed by id.

### Show places on a map

Before creating a map, run `places details` for the selected numeric IDs. Create
one map if at least one returned details record has both a numeric place ID and
coordinates. This applies to recommendations, comparisons, named-place
lookups, and other uses where a map could ground the user. See Response
formatting for which places go on it.

Create one `local_map` widget with `widget.create` and this payload:

```json
{
  "kind": "local_map",
  "data": {
    "elements": [
      {
        "kind": "rich_place",
        "place_id": "<numeric ID>",
        "name": "<name from the same result>",
        "coordinate": {
          "latitude": 0.0,
          "longitude": 0.0
        }
    ]
  }
```

- Replace the example coordinates with the values from the same keyed
  `places details` record. Use its canonical name. Omit a place whose details
  or coordinates are missing; never infer an ID or geocode a name.
- If creation fails, answer in text. Do not retry or build an HTML or image map.

### Identify a place from a photo

Use `places detect` when captured frames and GPS need to resolve which place the
user is at. It returns ranked candidates as `{place_id, place_name, confidence}`.
Pass a returned ID to `places details` for more. The optional 4th `--location`
field is the connected Wi-Fi BSSID; include it verbatim when known to improve
Home/Work matching, and never echo a raw BSSID back to the user.

## Response formatting

- Never name a place that did not come back from a tool.
- Match the framing to the ask. When the user wants a recommendation, give them
  two to three. When the request is broad, offer a few named results as a
  starting point.
- Name two to three places in text from the merged result set. Write each on
  its own line in exactly this shape: `**Name**, a sentence or two on why you
  chose it.` Open with one short line framing the answer before the places.
- Send the text as one message. Never add a second message after the map.
- No addresses, raw place IDs, coordinates, star ratings, review counts, or
  price levels in text.
- After a recommendation, note there are more options without itemizing; after
  a broad answer, offer to narrow to a recommendation.
- Cite factual claims sourced from `browser.search` using its normal citation
  format.
- Resolve every name you plan to use, closing line included, through
  `browser.search` before creating the map. Never name an unresolved place.
- Build the map from the most relevant places returned that have a place ID
  and coordinates. Don't rely solely on named places in your text as an
  indication of what places should appear on the map.
- The places you named come first on the map, in the order you named them,
  ahead of everything else.
- Create one map per answer. Include the returned `embed_token`.
- Never narrate or reference the map. No "I mapped things out for you"; "Take a look at the map", etc.

## Limits

- Do not write directions, turn-by-turn steps, maps links, or navigation
  controls.
- Do not estimate travel times or distances. Use only values returned by a tool.

## Jebakan

- `places details` tidak bisa mencari nama/alamat; hanya menerima id numerik dari hasil search.
- Jangan menurunkan id dari nama atau URL; bila tidak ada id numerik, jawab dari bukti search tanpa map.
- Satu panggilan search = satu area; beberapa kota/lingkungan butuh panggilan terpisah.
- Jangan menyebut tempat yang tidak muncul di hasil tool.
- Teks jawaban tanpa alamat, id, koordinat, rating, jumlah review, atau level harga.
- Satu map per jawaban, sertakan `embed_token`; jangan menarasikan atau merujuk map.
- BSSID Wi-Fi jangan pernah dipantulkan ke user.
- Tempat tutup permanen/sementara disaring kecuali user memintanya.
- Jangan mengarang jarak/waktu tempuh; hanya nilai dari tool.

## Sumber

- https://developers.google.com/maps/documentation/places/web-service/details
- https://developers.google.com/maps/documentation/places/web-service/text-search
- https://www.openstreetmap.org/

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
