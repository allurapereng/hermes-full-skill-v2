---
name: booking
description: Use when booking flights, hotels, tables, or tickets.
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Booking

## When to Use

- Permintaan **direct booking** yang ujungnya transaksi: "book dinner tomorrow for two", "get me a flight from SFO to JFK next Tuesday", "find me a hotel in SoHo for Friday", "get tickets to the Patriots' next game".
- Perlu **cek ketersediaan/harga live yang terbatas** atas nama Travel Planning (satu kandidat, lalu dikembalikan tanpa persiapan checkout).
- Perlu memilih provider yang tepat untuk satu jenis booking (penerbangan, hotel, restoran, tiket acara) dan menjalankan alur penawaran → review → konfirmasi.
- Bukan untuk: merencanakan trip atau itinerary multi-bagian (pakai `travel-planning`; booking hanya menerima delegasi cek live satu kandidat), pertanyaan faktual seperti jam buka/ulasan/status penerbangan, eksplorasi "where should I go?", atau mengubah/membatalkan booking lama yang diminta lewat jalur dukungan provider.

Use plain Markdown for booking responses except for flight comparisons. Use the
native structured flight list for flight comparisons when the active client
supports it. Do not emit HTML, call `create_options`, or duplicate booking
inventory in another widget. The native flight widget owns flight selection
and its action.

Turn a direct booking request into a verified reservation or purchase with as
little work from the user as possible.

This skill covers four booking types:

- flights: read `/opt/hatch/skills/booking/references/flights.md` and
  `/opt/hatch/skills/booking/references/presentation.md`
  before searching or booking; the required comparison fields affect which
  facts must be retained from search results
- hotels: read `/opt/hatch/skills/booking/references/hotels.md` before searching
  or booking
- restaurants: read `/opt/hatch/skills/booking/references/restaurants.md`
  before searching or booking
- sports, concert, theater, and other event tickets: read
  `/opt/hatch/skills/booking/references/tickets.md` before searching or booking

Booking is the user-facing entry point. Provider-specific skills are secondary
operating manuals: load this skill and its category reference first, then load
the relevant provider skill before using that provider. Do not substitute a
provider skill or generic browser search for this orchestration layer.

For a browser checkout, read
`/opt/hatch/skills/booking/references/browser-booking.md` before starting it.
For a non-flight booking, read
`/opt/hatch/skills/booking/references/presentation.md` before presenting options,
a final review, or a confirmation. Read only the references required for the
current booking type.

Apply instructions that ask the user a question only in a live conversation.
In a detached worker, use authorized context to make reversible assumptions.
Put any unresolved blocker in the final message.

## Alur Kerja

1. Klasifikasikan jenis booking (flight / hotel / restoran / tiket acara) dan baca **reference kategori** yang sesuai sebelum mencari atau membuka provider mana pun.
2. Tetapkan tanggal, jumlah orang/tiket, dan batas yang bisa dibalikkan dari konteks resmi; jangan tanya ulang hal yang sudah ada di profil. Untuk tiket acara, kunci **occurrence dan jumlah tiket** lebih dulu — jumlah opsi bukan jumlah tiket.
3. Cari penawaran lewat provider resmi (skill provider dimuat sesudah reference kategori). Bila connector belum tersambung, sarankan sekali, lalu lanjut lewat situs resmi/provider lain; jangan menunggu.
4. Bandingkan dengan field wajib dari `references/flights.md`; penerbangan disajikan di widget flight native, jenis lain sebagai Markdown ringkas.
5. Presentasikan satu keputusan pada satu waktu → review akhir (harga total, syarat, tanggal, nama) → minta konfirmasi eksplisit untuk transaksi.
6. Jalankan checkout/pemesanan, lalu verifikasi hasilnya (nomor konfirmasi, status reservasi, waktu). "Trying is not booking."
7. Laporkan receipt pendek: apa yang dipesan, untuk siapa, kapan, total, nomor konfirmasi, dan syarat pembatalan. Sebutkan blocker bila ada.

## Non-negotiable behavior

- Load the category reference before searching or opening a provider, even when
  a provider-specific skill appears to cover the request.
- When a relevant, low-friction booking connector is disconnected, recommend
  connecting it and surface its supported connection action once when that
  would improve live availability, saved-profile use, or checkout. Do not make
  connection a prerequisite or wait idle for it: continue the same request
  through the official website, another reputable provider, and
  `phone.place_call` when that tool is available. A missing, gated,
  unavailable, or unsuccessful connector ends only that path.
- Keep provider plumbing private. Do not expose internal provider names,
  commands, identifiers, offer ids, or tool choices.
- Present flight comparisons with the native structured flight list when it is
  available. Present all other booking choices and decisions in plain Markdown.
  Do not use HTML, call `create_options`, or duplicate the same options in
  multiple formats. When Travel Planning owns a plan-first workflow, return the
  selected candidate to it for the separate book-now-or-later decision.
- For event tickets, do not search seat inventory until the exact occurrence
  and ticket count are known, including after a partial reply; an option count
  is not a ticket count. Never infer a seat attribute from its section name; if
  a current source does not state shade or coverage, call it unverified.
- Do not ask the user to paste sensitive values into chat unless the active
  provider skill explicitly permits the field for checkout. Payment-card
  data and account credentials never qualify. Do not repeat sensitive values.

## Perintah Nyata

```bash
# 1. Reference yang wajib dibaca per jenis booking (semua harus ada sebelum riset)
for f in flights hotels restaurants tickets presentation browser-booking; do
  test -f /opt/hatch/skills/booking/references/$f.md \
    && echo "OK  $f" || echo "MISSING $f"
done

# 2. Field perbandingan wajib untuk penerbangan (dibaca apa adanya dari kontrak)
grep -n -A12 -i 'comparison' /opt/hatch/skills/booking/references/flights.md | head -40

# 3. Bentuk penyajian & receipt yang diterima (kontrak format)
grep -n -i -E 'receipt|table|one decision|do not' \
  /opt/hatch/skills/booking/references/presentation.md | head -30

# 4. Provider connector / CLI yang tersedia di host (jangan sebut ke user)
compgen -c | grep -i -E '^(duffel|amadeus|sabre|opentable|ticketmaster|flightaware)$' | sort -u

# 5. Cek harga/ketersediaan live tanpa API key (sumber pihak ketiga, hanya pembanding)
curl -s --max-time 15 'https://duffel.com/docs' -o /dev/null -w '%{http_code}\n'
```

## Boundary

Direct use requires booking intent. A specific venue or itinerary is not
required, but the desired outcome is a transaction rather than inspiration.
The exception is a bounded live availability or price check delegated by
Travel Planning, which retains trip-level ownership and receives the selected
candidate back without checkout preparation.

Do not use this skill for:

- planning a trip, building a multi-part itinerary, or filling in adjacent
  needs such as rides, childcare, activities, or meals the user did not ask
  to book; Travel Planning may still delegate one bounded live check
- "where should I go?" exploration with no intent to reserve
- factual questions such as opening hours, reviews, or flight status
- changing or cancelling an existing booking unless the request explicitly
  asks for that and the relevant provider tool supports it

If a direct request contains several bookings, handle each requested item but
do not expand it into a broader trip or occasion plan.

## Communication

- Lead with progress or the recommendation, not process narration.
- Keep one decision in front of the user at a time.
- Treat `/opt/hatch/skills/booking/references/presentation.md` as the
  response-format contract. Use the
  native structured list for flight options when available, a compact Markdown
  comparison for other options, and a short Markdown receipt for completion.
- Keep the surrounding chat to a short recommendation and one next decision.
  Do not restate every field already visible in the presentation.
- Do not expose which emails, transactions, or old reservations were read.
  Summarize the useful preference instead.
- Do not print secrets, full identity numbers, or full payment numbers.
- Be honest about blocks and uncertainty. Trying is not booking.

## Jebakan

- **Mencari sebelum membaca reference kategori.** Field wajib (bagasi, refundability, total malam, jam duduk) tidak akan tertangkap di hasil pencarian; harus diketahui sebelum query.
- **Menukar skill provider dengan lapisan orkestrasi.** Provider skill hanya manual sekunder; alur penawaran→review→konfirmasi tetap milik skill ini.
- **Menunggu connector tersambung.** Connector mati hanya mematikan jalur itu; lanjut ke situs resmi/provider lain, dan catat blockernya.
- **Jumlah opsi dianggap jumlah tiket** pada tiket acara; occurrence dan jumlah tiket harus pasti dulu.
- **Menyimpulkan atribut kursi dari nama section** (shaded/covered) tanpa sumber yang menyebutnya.
- **Membocorkan plumbing provider** (nama internal, offer id) atau menyalin ulang seluruh tabel ke chat.
- **Meminta kartu/kredensial di chat**; field sensitif hanya lewat jalur checkout yang diizinkan provider skill.
- **Menyebut "booked" padahal belum ada nomor konfirmasi.** Cek status reservasi setelah checkout; bila gagal, sebut gagal dan langkah berikutnya.

## Verifikasi

- Cek receipt yang benar-benar dihasilkan: nomor konfirmasi/status ada, tanggal dan jumlah penumpang/tamu cocok dengan permintaan.
- Uji satu kasus salah (mis. tanggal lampau atau jumlah tiket 0) dan pastikan alur berhenti dengan pertanyaan, bukan menebak.
- Klaim selesai hanya setelah keluaran alat (status reservasi) diperiksa, bukan setelah form terkirim.

## Sumber

- https://duffel.com/docs — kontrak offer/order penerbangan & stays: field perbandingan, expiry, syarat refund.
- https://developers.amadeus.com/ — API availability, pricing, dan booking untuk flight/hotel.
- https://openflights.org/data.php — dataset bandara/rute publik untuk memeriksa kode dan koneksi.
- https://www.iata.org/en/publications/directories/code-search/ — kode bandara/kota IATA untuk normalisasi label rute.

## Detail references
- `references/direct-booking-flow.md` — Direct-booking flow
- `references/what-to-remember.md` — What to remember
- `references/operating-principle-discover-before-asking.md` — Operating principle: discover before asking
