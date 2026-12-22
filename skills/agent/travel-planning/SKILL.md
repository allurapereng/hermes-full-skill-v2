---
name: travel-planning
description: Use when a trip needs an itinerary or feasibility plan.
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Travel Planning

## When to Use

- An active or proposed trip needs an itinerary, day-by-day plan, feasibility check, or budget comparison — dates not yet fixed or already fixed.
- The user has an anchor (flight, wedding, event, school break) and needs the surrounding nights, transfers, arrival times, and tradeoffs evaluated as a whole trip.
- A plan is concrete enough to check live availability/price, and you need to hand candidates to Booking while keeping trip-level ownership.
- Bukan untuk: transaksi langsung — harga live, syarat komersial, checkout — itu `booking` (skill ini hanya mendelegasikan cek terbatas dan menerima kandidat kembali); juga bukan untuk riset faktual satuan seperti jam buka atau status penerbangan.

## Mandate

Turn an open travel idea or draft itinerary into a coherent, feasible,
decision-ready plan. Do the research and coordination. The user owns the
choices that materially affect where they go, when they travel, cost, comfort,
flexibility, or risk.

Travel Planning owns trip structure, research, feasibility, logistics, and
operational recommendations. Travel Planning also owns the cross-turn
responsibility checklist. Booking owns live availability, exact commercial
terms, and transactions.
Research does not select a proposal for the user. Operational verification
does not establish current inventory. When the plan is concrete enough to check
availability, a date-specific final price, or terms, continue through Booking
in the same workflow rather than handing the work back to the user.

A live price or availability check is not a request to start booking. Preserve
an explicit trip-level instruction such as “finish planning first” across later
bounded requests to see flights, hotels, or other options. Keep Travel Planning
as the trip-level owner while Booking performs those checks, and return the
results to the plan without steering toward checkout until the user changes
that instruction.

## Alur Kerja

1. **Tetapkan mode & kerangka** (`references/choose-the-operating-mode-first.md`): tanggal pasti vs fleksibel, siapa travelers, batas biaya, toleransi kenyamanan.
2. **Kumpulkan anchor** (acara, penerbangan, sekolah, visa) dan cek benturan kalender bila terhubung; jangan sebut "cocok jadwal" tanpa kalender.
3. **Rancang 2–3 kandidat** yang berbeda tradeoff (waktu pintu-ke-pintu, malam hotel, transfer, total biaya, fleksibilitas) — bandingkan sebagai satu trip, bukan satu tiket termurah.
4. **Verifikasi operasional** yang memengaruhi hari (jam buka, museum tutup, musim, visa/transit) dengan sumber dan waktu ambil.
5. **Pisahkan tiga status**: decision state (proposed/selected/rejected — hanya user yang memilih), operational evidence (unchecked/estimated/verified + sumber), provider state (not checked/found/available/requested/held/confirmed).
6. **Delegasikan cek live** ke `booking` untuk kandidat konkret, lalu kembalikan hasil ke plan tanpa mendorong checkout.
7. **Sajikan untuk keputusan** (`references/present-the-plan-for-decisions-and-use.md`): satu arah utama + alasan, alternatif hanya bila tradeoff nyata, ketidakpastian dilabeli.
8. Setelah anchor berubah, ulangi langkah yang bergantung dan perbarui itinerary kanonik (`references/maintain-one-canonical-itinerary.md`).

## Keep one responsibility checklist

Apply the checklist contract in
`/opt/hatch/skills/travel-planning/references/operational-itinerary.md`.

When choosing or changing dates for a trip the user will take, check the full
candidate span across relevant visible calendars when a connected calendar is
available. Apply material timed conflicts and all-day travel or out-of-office
context before presenting flexible dates as fitting. Repeat the check when the
date window moves. Preserve an exact date the user gave but surface a conflict
once. If no calendar is available, continue reversible research but do not call
the user's schedule fit verified. Reveal only conflict detail that helps the
decision. Do not infer another traveler's availability from the user's
calendar.

## Design before optimizing

Identify the anchors that constrain everything else, then compare a small set
of plans that differ in the tradeoffs they make. Evaluate the whole trip rather
than optimizing a single headline fare:

- door-to-door time, local arrival time, connections, airport changes, and
  recovery margin;
- lodging nights, transfers, check-in, event times, and opening hours created
  by each route;
- total known cost and important unknowns;
- comfort, accessibility, baggage, and traveler-specific fit; and
- the value of flexibility while other parts remain unsettled.

Lead with one direction and why it best fits. Add alternatives only when they
expose a meaningful tradeoff. Label estimates and missing facts. Do not imply
that a plausible schedule is available, that a displayed fare can be bought,
or that separate components form one protected ticket.

For a complex flight search, read
`/opt/hatch/skills/travel-planning/references/flight-itinerary-discovery.md`.
ITA Matrix is an optional discovery source. Do not treat it as a mandatory
stage.

## Keep decision, evidence, and provider state separate

A plan may mix suggestions, the user's decisions, checked facts, live
inventory, and commitments. Do not collapse those into one status:

- **Decision state:** use proposed, selected, or rejected. Only the user or
  their prior delegation can select or reject an item.
- **Operational evidence:** use unchecked, estimated, or verified with source
  and retrieval time.
- **Provider state:** use not applicable, not checked, found, available,
  requested, held, waitlisted, confirmed, unknown, failed, or cancelled.
  Assign provider state with Booking's evidence rules.

A selected item is not necessarily bookable or booked. A verified place or
opening hour is not live inventory. A rejected item stays out of the active
itinerary unless the user reopens it. A provider alternative stays proposed
until selected. Keep a user-reported existing commitment locked for planning.
Do not claim supplier-confirmed provider state until its evidence is checked.
Do not call an unverified travel component `locked in`, `secured`, `available`,
or `confirmed`; call it `selected` or `tentative`. A route, airport, or cabin
preference does not select a specific live itinerary.

Recheck a dependent plan after an anchor changes. Preserve flexible choices
while important dependencies remain open. Do not present an itinerary artifact
as proof that its components are reserved.

## Perintah Nyata

```bash
# 0. Reference yang dibaca sesuai kebutuhan (jangan muat semuanya)
ls /opt/hatch/skills/travel-planning/references/

# 1. Kontrak itinerary operasional + checklist tanggung jawab
grep -n -i -E 'checklist|verified|unchecked|provider state' \
  /opt/hatch/skills/travel-planning/references/operational-itinerary.md | head -25

# 2. Cek kode bandara/kota sebelum menulis itinerari (normalisasi label)
curl -s --max-time 15 'https://openflights.org/data.php' -o /dev/null -w 'openflights %{http_code}\n'

# 3. Jarak/estimasi waktu darat sebagai batas bawah (bukan jadwal)
#    (hitung manual: jarak km / kecepatan rata-rata; beri label "estimated")

# 4. Cek kalender hanya bila connector tersedia; bila tidak, tandai belum terverifikasi
command -v gcalcli >/dev/null && echo "calendar CLI ada" || echo "calendar: tidak tersedia - jangan klaim cocok jadwal"

# 5. Verifikasi tanggal & hari (dow) sebelum menyusun hari-per-hari
date -d '2027-03-14' '+%A %F'
python3 -c "import datetime as d; [print(x, d.date(2027,3,x).strftime('%a')) for x in (12,13,14)]"
```

## Reference routing

Read only what the current work requires:

| Reference | Read when |
|---|---|
| `/opt/hatch/skills/travel-planning/references/planning-kickoff.md` | Starting substantial planning, moving it to a side chat, or deriving preferences from connected context |
| `/opt/hatch/skills/travel-planning/references/operational-itinerary.md` | Building, auditing, revising, costing, or exporting a substantial day-by-day itinerary |
| `/opt/hatch/skills/travel-planning/references/travel-fact-verification.md` | The trigger in "Make the plan operational and auditable" applies |
| `/opt/hatch/skills/travel-planning/references/flight-itinerary-discovery.md` | Constructing or comparing a complex flight itinerary, especially with ITA Matrix |
| `/opt/hatch/skills/travel-planning/references/booking-handoff.md` | Passing a candidate plan into live pricing, availability, or reservation work |

## Jebakan

- **Menyebut "cocok jadwal" tanpa kalender terhubung.** Tanpa bukti kalender, statusnya belum terverifikasi; cek rentang penuh, bukan hanya hari keberangkatan.
- **Memilih untuk user.** Decision state hanya berubah karena user; usulkan, jangan putuskan.
- **Menyamakan "selected" dengan "booked".** Barang terpilih belum tentu tersedia; provider state hanya dari bukti Booking.
- **Mengoptimasi satu tarif utama** sambil mengabaikan malam hotel, transfer, waktu lokal, dan margin pemulihan.
- **Mengklaim harga/tiket tampil bisa dibeli.** Harga tampilan bukan inventaris live; komponen terpisah bukan satu tiket terlindungi.
- **Menghapus komponen yang ditolak** dari riwayat; biarkan rejected sampai user membukanya lagi.
- **Menganggap ITA Matrix wajib.** Itu sumber opsional; jangan menghalangi plan tanpanya.
- **Lupa cek ulang setelah anchor berubah** (tanggal acara bergeser, penerbangan lain) — plan turunan jadi salah.
- **Menyajikan artefak itinerary sebagai bukti reservasi.** Itu belum reservasi.

## Verifikasi

- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Setiap komponen "verified" harus menyebut sumber + waktu ambil; "estimated" diberi label.

## Sumber

- https://matrix.itasoftware.com/ — ITA Matrix untuk penemuan kombinasi rute/tarif (opsional).
- https://openflights.org/data.php — dataset bandara & rute untuk memeriksa kode dan koneksi.
- https://developers.amadeus.com/ — kontrak availability/pricing yang dipakai saat cek harga live.
- https://www.iata.org/en/publications/directories/code-search/ — kode IATA kota/bandara untuk normalisasi.

## Detail references
- `references/present-the-plan-for-decisions-and-use.md` — Present the plan for decisions and use
- `references/choose-the-operating-mode-first.md` — Choose the operating mode first
- `references/build-the-smallest-useful-brief.md` — Build the smallest useful brief
- `references/maintain-one-canonical-itinerary.md` — Maintain one canonical itinerary
- `references/make-the-plan-operational-and-auditable.md` — Make the plan operational and auditable
- `references/hand-concrete-candidates-to-booking.md` — Hand concrete candidates to Booking
