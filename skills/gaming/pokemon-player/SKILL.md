---
name: pokemon-player
description: "Use when playing Pokemon via headless emulation."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [gaming, pokemon, emulator, pyboy, rest-api]
triggers:
  - "play pokemon"
  - "start pokemon / lanjutkan save pokemon"
  - "AI plays Pokemon Red / FireRed"
dependencies: [pokemon-agent, pyboy, ROM milik user]
metadata:
  hermes:
    category: gaming
---

# Pokemon Player

Memainkan Pokemon lewat emulasi headless dengan paket `pokemon-agent` (PyBoy untuk Game Boy,
PyGBA untuk GBA). Agen membaca state dari RAM + screenshot, lalu mengirim aksi pendek lewat
REST API. Tidak butuh display/X11.

## When to use

- User bilang "play pokemon", "start pokemon", "pokemon game", atau merujuk file ROM.
- User minta melanjutkan save/playthrough (sesi game) yang sudah ada.
- User ingin menonton agen bermain lewat dashboard.
- Perlu menguji agent loop pada Pokemon Red/Blue (Game Boy) atau FireRed (GBA).

**Bukan untuk:** mengunduh atau menyediakan file ROM (selalu minta ROM milik user);
emulator game lain; bermain di server tanpa izin; mengklaim progres tanpa membaca state.

## Prasyarat

- Python 3.10+, `pip install pokemon-agent pyboy` (dashboard: `pokemon-agent[dashboard]`).
- ROM milik user, mis. `roms/pokemon_red.gb`.
- Server berjalan: `pokemon-agent serve --rom <rom> --port 9876` (default 8765; pilih satu
  dan konsisten). Verifikasi `GET /health`.
- Untuk GBA/FireRed: butuh PyGBA dan dukungan memory reader FireRed (masih tahap lanjut —
  cek README sebelum menjanjikan).

## Langkah kerja

1. **Siapkan.** Cek venv/instalasi; bila checkout sudah ada (`~/pokemon-agent`), pakai itu.
   Jangan clone ulang. Minta ROM ke user bila belum ada.
2. **Jalankan server.** `pokemon-agent serve --rom ... --port 9876 &`; tunggu ~4 detik;
   `curl -s localhost:9876/health`. Untuk melanjutkan: `--load-state <nama>`.
3. **Pilih sesi.** `GET /games` atau `POST /games/new` dengan nama; muat sesi
   `POST /games/<id>/load`. Satu sesi mengikat save, memori, dan objective.
4. **Observasi.** `GET /state` (posisi, HP, battle, dialog, collision) **dan** `GET /screenshot`
   (atau `/screenshot/grid` untuk overlay A1..J9). Selalu dua-duanya: RAM memberi angka,
   vision memberi orientasi spasial.
5. **Putuskan.** Prioritas: dialog > battle > heal > objective cerita > latihan > eksplorasi.
6. **Aksi pendek.** `POST /action` dengan 2–4 aksi, bukan 10–15. Setelah warp pintu/tangga,
   tambah `wait_60` 2–3×.
7. **Verifikasi.** Screenshot + `vision_analyze` setiap rangkaian gerakan; tanpa vision
   hampir pasti tersesat. Catat progres dengan prefix `PKM:`.
8. **Simpan berkala.** `POST /save` tiap 15–20 giliran, sebelum gym/rival, sebelum kota/
   dungeon baru. Saat berhenti: save, update `PKM:PROGRESS`, matikan server + tunnel.

## Contoh

```bash
# start + health
pokemon-agent serve --rom roms/pokemon_red.gb --port 9876 &
sleep 4
curl -s localhost:9876/health

# observasi
curl -s localhost:9876/state | python -m json.tool | head -40
curl -s localhost:9876/screenshot -o /tmp/pokemon.png
curl -s localhost:9876/map/ascii | head

# aksi pendek (2-4)
curl -s -X POST localhost:9876/action -H 'Content-Type: application/json' \
  -d '{"actions":["walk_up","walk_up","press_a"]}'

# save / load
curl -s -X POST localhost:9876/save -d '{"name":"before_brock"}'
curl -s -X POST localhost:9876/load -d '{"name":"before_brock"}'
```

Aksi yang dikenal: `press_a`, `press_b`, `press_start`, `walk_up/down/left/right`,
`hold_b_N`, `wait_60`, `a_until_dialog_end`.

## Strategi tempur

1. Mau menangkap? Lemahkan dulu, baru lempar Poke Ball.
2. Liar yang tidak perlu? `RUN`.
3. Ada keunggulan tipe? Pakai jurus super-effective.
4. Tidak ada? Pakai STAB terkuat.
5. HP rendah? Ganti atau minum Potion.

Gen 1: Special = offense + defense untuk jurus khusus; Psychic dominan (Ghost bugged);
crit berbasis Speed; Wrap/Bind mengunci lawan; Focus Energy justru menurunkan crit.

## Edge case

- **ROM tidak ada.** Jangan mengunduh/menyediakan ROM; minta user. Tanpa ROM server gagal.
- **Port bentrok.** Default 8765, referensi startup memakai 9876; pilih satu dan pakai
  konsisten di semua curl/dashboard.
- **Tunnel berubah.** URL localhost.run berubah tiap restart; beri user URL baru (dashboard
  diakhiri `/dashboard/`).
- **Dialog detection RAM tidak andal.** Verifikasi dengan screenshot; jangan mengandalkan
  flag dialog saja.
- **Warp/pintu.** Selalu `wait_60` 2–3× setelah warp; kalau tidak, aksi berikutnya hilang.
- **Ledge/tersesat.** Setelah keluar gedung, minggir dulu sebelum ke utara; pakai
  `/map/ascii` atau `/screenshot/grid` untuk koreksi.
- **Aksi terlalu banyak.** >4–5 aksi tanpa cek vision = tersesat; pecah.
- **Save menimpa.** Nama save deskriptif; jangan menimpa save penting tanpa alasan.
- **Sesi salah.** `GET /games/current` sebelum lanjut; load sesi yang benar.

## Guardrail

- Jangan pernah mengunduh atau membagikan file ROM; itu tanggung jawab user.
- Jangan mengklaim kemajuan (badge, level, lokasi) tanpa bukti `/state` + screenshot.
- Jangan menjalankan aksi destruktif di save utama tanpa save pendamping.
- Hentikan server/tunnel saat selesai agar tidak meninggalkan proses.
- Hormati hak cipta game; skill ini untuk playthrough pribadi.

## Kriteria selesai

- [ ] Server health OK dan sesi game yang benar aktif.
- [ ] Progres diverifikasi dari `/state` dan screenshot (vision).
- [ ] Save dibuat dengan nama deskriptif; tersedia di `/saves`.
- [ ] Saat berhenti: memori `PKM:PROGRESS` diperbarui dan proses dimatikan.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://github.com/NousResearch/pokemon-agent/blob/main/README.md — dibuka 2026-12-21
- https://raw.githubusercontent.com/NousResearch/pokemon-agent/main/README.md — dibuka 2026-12-21
- `references/startup-procedure.md`, `references/critical-tips-from-experience.md` (lokal)
