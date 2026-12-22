---
name: device-data
description: 'Use when reading cached contacts and calendar events.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Device Data

## When to Use

- Mencari kontak atau acara kalender yang tersimpan lokal di Muse saat perangkat offline atau tidak punya `contacts.search`/`calendar.search`.
- Memeriksa kesegaran cache (`device-data contacts status`) atau menghapus salinan kontak/kalender lokal atas permintaan eksplisit user.
- Melihat daftar device terpairing dan membatasi pencarian dengan `--device <node_id>`.
- Bukan untuk: membaca langsung dari perangkat (pakai connector device), pesan/email, atau menghapus data tanpa permintaan eksplisit.

## Alur kerja

1. Mulai dengan `device-data --help`; cek `device-data contacts status` untuk kesegaran dan cakupan cache.
2. Cari dengan `--query` (dan `--phone-label`/`--locale` bila relevan); tanpa `--query` untuk daftar.
3. Jika hasil kosong: periksa `search_complete`, `corpus_overflow`, `preprocessing_overflow`, `result_overflow` sebelum menyimpulkan "tidak ada".
4. Paginate dengan `--offset += count` selama `has_more`.
5. Baca `selection_evidence` dan `phone_selection`; bila `requires_spoken_name_clarification` atau `requires_phone_clarification` true, tanya user alih-alih memilih.
6. Hapus hanya setelah user menyebut target dan mengonfirmasi salinan lokal; `--delete-all` per source.
7. Laporkan hanya field yang diminta; jangan tampilkan metadata internal berlebih.

## Purpose

Read cached contacts and calendar events directly from Muse storage, without
contacting the device. Use it when a live read is not possible: the device is
offline, or it does not offer `contacts.search`/`calendar.search`. Delete all
locally stored contacts or calendar data when the user explicitly requests it.
The tool does not contact or mutate a device.

## Commands

```bash
device-data --help
device-data contacts status
device-data contacts --delete-all
device-data contacts search --match-mode ranked \
                            [--query <text> [--phone-label <text>] \
                             [--locale <bcp-47>]] \
                            [--device <node_id>] [--limit <n>] [--offset <n>]
device-data calendar search [--query <text>] [--device <node_id>] \
                            [--start-date <YYYY-MM-DD>] \
                            [--end-date <YYYY-MM-DD>]
device-data calendar --delete-all
```

Both searches default to every eligible paired device. Use `--device` to scope
to one and omit `--query` to list.

Contact search combines literal display-name, phone, and email substring
matches with token-level exact, locale-aware personal-name nickname, and
phonetic name matching. With no locale or an English locale, ranked search
applies OACR-style fuzzy matching only after ordinary name matching returns
nothing for that source device. It compares cleaned query tokens of at least
four characters against the cleaned full name and canonical indexed name
tokens, including simplified name variants, allows one edit, and returns at
most three fuzzy candidates per source device. Explicit non-English locales
retain the existing bounded Unicode full-name edit-distance fallback.
Ranked name evidence feeds the downstream call-authorization policy. Fuzzy,
partial, and phonetic evidence must pass bounded token revalidation before a
complete singleton autodials; literal matches never autodial. Nickname
singletons rely on the explicit locale-selected nickname map. Weak, ambiguous,
incomplete, or unanchored matches still require confirmation.

Ranked results also include `selection_evidence`. Its
`spoken_name_collision_pairs` identifies differently spelled plausible matches
whose full names have strong phonetic coverage in both directions; a nonempty
list sets `requires_spoken_name_clarification`, because spoken input has not
selected between them. Collision entries carry a comma-separated
`spoken_spelling` suitable for distinct TTS pronunciation in either a call or
message clarification.
Each contact includes `phone_selection`, which groups safely equivalent
formatting variants into one destination and reports
`distinct_usable_phone_count` and
`requires_phone_clarification`. When `--phone-label` is present,
`requested_label_match_count` reports how many distinct destinations carry
that label or a recognized equivalent such as `cell` and `mobile`. Each option
includes a TTS-safe `spoken_suffix` for the rare case where labels do not
distinguish the saved lines.

Compound given names match as a unit: under the English default, `Mary Ann`
can find a contact named `Mary`. Pass `--locale` to select the
French, Italian, or Spanish nickname map when the user's locale is known; for
example, `Mamen` finds `María del Carmen` with `--locale es`, and `Coco` finds
`Jean Claude` with `--locale fr`. Language subtags `ar`, `ja`, `zh`, and `ko`
disable nickname matching; every other locale without a dedicated map uses the
English fallback. If the locale is unavailable, omit the flag to use that
English nickname, fuzzy, and spoken-emoji default. Queries containing Chinese,
Japanese, or Korean characters retain the bounded whole-name edit-distance
fallback without requiring locale plumbing. Explicit non-English locales do not
inherit English spoken-emoji labels. Phone matching ignores formatting
and country-code differences when the final seven digits agree, but only for a
phone-shaped
query; digits embedded in names or emails do not activate phone matching.
Ranked name search is order-independent, treats apostrophes and
hyphens symmetrically, tolerates repeated or unmatched query words, and reports
coarse `match` evidence (`class`, matched/total tokens, and unmatched tokens).
Results are a single ranked, paginated list; they do not assert that one contact
has been selected. Pass an explicitly requested phone type through
`--phone-label` rather than including it in the name query. Phone numbers are
ordered by the requested label first, then mobile, home, work, other, and custom
labels. Results report `phone_label_matched`; a label miss does not exclude the
contact.
Organization and job title are included when available. Ranked results can be
paged by advancing `offset` by the returned `count` while `has_more` is true.
`search_complete` is false when the scoped contact corpus, bounded
preprocessing, or a ranked result bound overflows, independently from
pagination; inspect
`corpus_overflow`, `preprocessing_overflow`, and `result_overflow` for the
cause. `fuzzy_overflow` separately reports that English fuzzy recovery hit its
non-pageable, per-source confirmation cap; it does not make an otherwise exact
result incomplete.

## Jebakan

- Hasil kosong bukan bukti tidak ada: `search_complete=false` atau overflow berarti korpus terpotong.
- `--delete-all` menghapus cache, staging, dan sync state di semua device; sync berikutnya bisa menulis lagi.
- `--offset` dinaikkan sebesar `count` yang dikembalikan, bukan `--limit`.
- `end_date` inklusif; untuk single day pakai tanggal yang sama di `--start-date` dan `--end-date`.
- Acara `all_day` punya nilai date-only yang tidak boleh digeser zona; acara `timed` punya UTC + `user_timezone`.
- Cache kontak bisa basi; cek `contacts status` sebelum mengklaim data terkini.
- Pencocokan telepon memakai 7 digit terakhir; jangan mengautodial kontak dengan evidence lemah.

## Perintah nyata

```bash
device-data contacts status
device-data contacts search --match-mode ranked --query "Budi" --limit 10
device-data contacts search --match-mode ranked --query "Mama" --phone-label mobile --limit 5
device-data calendar search --query "dentist" --start-date 2026-12-01 --end-date 2026-12-31
device-data calendar search --device <node_id> --start-date 2026-12-21 --end-date 2026-12-21
device-data contacts --delete-all      # hanya setelah konfirmasi eksplisit
```

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Detail references
- `references/operating-rules.md` — Operating Rules

## Sumber

- https://www.rfc-editor.org/rfc/rfc6350 — vCard 4.0: field kontak, nomor telepon, label.
- https://www.rfc-editor.org/rfc/rfc5545 — iCalendar: `DATE` vs `DATE-TIME`, timezone, `RRULE`.
