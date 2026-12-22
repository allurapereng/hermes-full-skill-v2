---
name: spotify
description: 'Use when searching, playing or managing Spotify content.'
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [spotify, music, podcasts, playlists, playback, cli]
triggers: [putar lagu spotify, cari musik spotify, kelola playlist spotify, spotify-api]
dependencies: [spotify-api, save-to-spotify]
metadata:
  hermes:
    category: agent
    tags: [spotify, music, podcasts, playlists, playback, cli]
    related_skills: [muse-early-access, media-library, wearable-device-skills]
---

# Spotify

## When to Use
Discover, search, and manage Spotify music, podcasts, and playlists through the installed `spotify-api` CLI.

- User minta cari/putar lagu, album, artis, podcast, atau episode di Spotify.
- User minta kelola library atau playlist (buat, tambah, ganti nama) atau cek status koneksi.
- User minta hapus show/episode yang dibuat lewat Save to Spotify (`save-to-spotify`).

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: membaca file audio lokal atau library foto (`media-library`), atau memutar ke perangkat wearable tanpa `music_fulfillment` (lihat `references/tooling.md` bagian Wearable).

## Purpose
Use `spotify-api` to browse personalized Spotify content, search for music and podcasts, manage the user's library and playlists, and check saveability of items. Use `save-to-spotify` to manage shows and episodes you created through Save to Spotify.

## Auth
`spotify-api` owns the Spotify connection workflow.

Auth contract:
- Run `spotify-api status` first.
- If not connected, run `spotify-api authorize-url`. Present the returned URL as a hyperlink with the text `[Connect to Spotify](<connect_url>)`; do not show or paste the raw URL.
- If playlist changes stop working after a reconnect, re-link so the token is minted with the latest requested scopes.
- If the user wants to disconnect, run `spotify-api disconnect`. When `disconnect_url` is present, replace `<disconnect_url>` with the returned URL and share only this Markdown link: `[Disconnect Spotify](<disconnect_url>)`; explain that the user must open it to confirm. When no URL is returned and the command succeeds, `spotify-api status` may be used to verify the disconnection.
- Do not pass secrets on the command line.

## Operating Rules
1. Verify connection with `spotify-api status` before `spotify-api` data calls. For Save to Spotify management, start with `save-to-spotify --json shows`; if it reports a token or connection error, ask the user to connect Spotify in Settings → Connections → Spotify, then retry. If it reports that management is unavailable, do not present reconnection as a fix.
2. Browse with `search`, `library`, and `experience`. Extract relevant items; never dump full responses.
3. When a section includes `next`, call `spotify-api next-page --url <next>` to fetch additional pages. Continue following `next` until it is absent or the user has enough results.
4. The documented Save to Spotify show and episode deletions may proceed from a clear, unambiguous user request without an additional confirmation. Do not promise unsupported `spotify-api` cleanup (unsave/remove, playlist deletion, remove-from-playlist, or reordering).
5. Playback requires an active Spotify Connect device. Run `spotify-api devices` or `spotify-api now-playing` first and prefer an explicit `--target-device-id` where supported.
6. Every response referencing existing Spotify content must include a Spotify deep link. Use `spotify_url`, or construct `https://open.spotify.com/{type}/{id}` from `spotify_uri`. A Save to Spotify deletion confirmation is the exception: the resource no longer exists, so name the deleted title without exposing its internal ID or constructing a dead link.
7. Reference Spotify by name ("on Spotify" / "via Spotify") whenever you surface content or confirm an action.
8. Flag explicit content: when `is_explicit: true`, show `[E]` next to the title.
9. After any playback change (`play`, `skip`, `previous`, `resume`), follow up with `now-playing` and name the track plus creator; never confirm with only a device name.
10. A successful playback response means the action took effect. If playback still errors after CLI retries, surface it once in plain user-facing language. If an action is not available, point the user to the Spotify app rather than speculating.
11. If an exact song or album by an artist is missing from search, or a known Spotify item cannot be resolved for playlist or playback actions, do not substitute a cover, tribute, karaoke, or similarly named item. Relay `catalog_fallback.message` verbatim; it already renders the approved Muse copy with Markdown links to the requested content search and the exact artist page. Do not add a cause, preamble, follow-up, or alternative wording; blame the user's account; suggest reconnecting; or claim the item was removed from Spotify.

## Alur kerja

1. `spotify-api status` → kalau belum tersambung, jalankan `spotify-api authorize-url` dan tampilkan tautan `[Connect to Spotify](...)`.
2. Untuk pencarian: format query persis `"<song or album> by <artist>"`; pilih `--search-type TRACKS|ALBUMS|ARTISTS|PLAYLISTS|EPISODES|PODCASTS`.
3. Ambil item yang relevan saja; jangan cetak seluruh respons.
4. Untuk playback: `spotify-api devices` dulu, lalu `play --context-uri <uri> --target-device-id <id>`, dan konfirmasi dengan `now-playing`.
5. Untuk hapus show/episode Save to Spotify: `save-to-spotify --json shows` → cocokkan judul → hapus → poll 5-10 detik sampai 60 detik.
6. Akhiri dengan tautan `https://open.spotify.com/{type}/{id}` dan nama item; tandai `[E]` bila eksplisit.

### Perintah nyata

```bash
# koneksi
spotify-api status
spotify-api authorize-url
spotify-api disconnect

# cari & jelajah
spotify-api search --query "Bohemian Rhapsody by Queen" --search-type TRACKS
spotify-api experience --id spotify:album:1DFixLWuPkv3KT3TnV35m3
spotify-api next-page --url "<section_next_url>"
spotify-api library --filter PLAYLISTS

# playlist
spotify-api create-collection --name "Kerja Pagi"
spotify-api add-to-collection --collection-uri spotify:playlist:<id> --uris spotify:track:<id1>,spotify:track:<id2>
spotify-api update-collection --collection-uri spotify:playlist:<id> --name "Kerja Pagi v2"

# playback
spotify-api devices
spotify-api play --context-uri spotify:album:<id> --target-device-id <device_id>
spotify-api now-playing
spotify-api pause
spotify-api skip
spotify-api seek --position-ms 42000
spotify-api set-volume --volume-percent 60 --target-device-id <device_id>
spotify-api add-to-queue --item-uri spotify:track:<id>

# save to spotify (show/episode yang dibuat lewat fitur ini)
save-to-spotify --json shows
save-to-spotify --json shows get <show-id>
save-to-spotify --json episodes --show-id <show-id>
save-to-spotify --json episodes delete <episode-id> --show-id <show-id>
```

## Jebakan

- **`--search-type SHOWS`** → nilai tidak valid; pakai `PODCASTS` untuk mencari show, lalu `experience --id <show_uri>` untuk daftar episode.
- **`--filter TRACKS` di `library`** → ditolak; `library` hanya menerima `ALBUMS|ARTISTS|PLAYLISTS|EPISODES|PODCASTS|SHOWS|PODCASTS_AND_SHOWS`. Untuk track, pakai `library` tanpa filter atau `search --search-type TRACKS`.
- **`--filter` diisi nama field** (`title`, `items.title`) → itu kategory konten, bukan proyeksi field; permintaan gagal.
- **`play` tanpa device aktif** → error; selalu `devices` dulu. `add-to-queue` juga butuh Connect device.
- **`catalog_fallback.message` diubah/diringkas** → jangan. Tempel verbatim; objek itu sudah membawa tautan yang benar. Jangan ganti dengan cover/karaoke.
- **Menjanjikan `remove`/`check-saved`/`reorder-collection`** → perintah itu tidak diekspos; katakan tidak tersedia dan arahkan ke aplikasi Spotify.
- **Konfirmasi playback dengan nama device saja** → wajib `now-playing` dan sebut track + artis.
- **Hapus episode langsung lewat `spotify-api`** → show/episode Save to Spotify dikelola `save-to-spotify`, bukan `spotify-api`/podcasters.spotify.com.
- **Polling penghapusan terlalu cepat** → daftar Spotify butuh ~1 menit; poll tiap 5-10 detik, jangan kirim ulang delete.
- **Tautan mati untuk item yang dihapus** → sebut judulnya saja; jangan bangun URL.
- **Token setelah reconnect tidak punya scope playlist** → re-link agar token dimintai scope terbaru.

## Referensi lengkap

`references/tooling.md` memuat seluruh perintah (termasuk wearable `wearable-play` + `devices invoke music_fulfillment`) dan daftar perintah yang tidak tersedia.

## Verifikasi

- `spotify-api status` mengembalikan status tersambung sebelum panggilan data apa pun.
- Setiap respons yang menyebut konten menyertakan deep link `https://open.spotify.com/...`.
- Setelah `play`/`skip`, `now-playing` menunjukkan track dan artis yang diminta.
- Hapus show/episode: ID tidak muncul lagi di inventaris dalam ≤60 detik.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developer.spotify.com/documentation/web-api — Web API: objek track/album/show/episode, `external_urls`, dan bentuk respons.
- https://developer.spotify.com/documentation/web-api/reference/search — parameter `q`, `type` (`track`, `album`, `artist`, `playlist`, `episode`, `show`), dan `limit`/`offset`.
- https://developer.spotify.com/documentation/web-api/concepts/scopes — scope OAuth yang dibutuhkan untuk library, playlist, dan playback.
- https://developer.spotify.com/documentation/web-api/reference/get-the-users-currently-playing-track — endpoint now-playing untuk verifikasi playback.
