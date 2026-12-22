---
name: voice-design
description: 'Use when choosing or designing a new speaking voice.'
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
    tags: [voice, tts, muse, design, speech]
    triggers: [ganti suara, voice baru, design a voice, pilih voice, custom voice]
    related_skills: [voice-selector, tts]
---

# Voice design

## When to Use

- Pengguna minta memilih atau mengganti suara bicara (voice) untuk panggilan atau jawaban bersuara.
- Pengguna minta membuat suara kustom baru ("bikin suara baru", "design a voice").
- Pengguna memberi deskripsi sifat suara (mis. "tenang, rendah, sedikit serak") dan ingin satu hasil terpilih.
- Pengguna minta 2–3 opsi suara untuk dibandingkan, tanpa memilih salah satu.
- Bukan untuk: katalog suara statis Jarvis (`voice-selector`), menyintesis teks jadi audio (`tts`), atau memilih model TTS/parameter mesin (`tts`).

Help the user choose a new voice. By default, one result is selected
immediately. An explicit request for two or three options returns existing
voices without selecting one. Never present a picker or create a widget.

## Alur kerja

1. Dengarkan permintaan; bila tidak ada arah sama sekali, tanya SATU pertanyaan singkat (deskripsikan atau pilihkan). Jangan mulai desain sebelum dijawab.
2. Tentukan mode: `allow_create_new_voices`, `candidate_count`, `require_new_voice` sesuai aturan di bawah.
3. Panggil `muse.voice_options` SEKALI dengan permintaan lengkap di field `request`.
4. Laporkan hasil persis seperti yang dikembalikan alat; sebut nama tampilan suara, bukan ID.
5. Jangan memanggil `muse.design_voice` sendiri — layanan rewrite yang mengisi prompt akustik, nama, dan teks pratinjau.

## Start naturally

Let the user's request lead. If they only say they want a new or custom voice
without giving any direction, ask one short question: do they want to describe
the voice, or should you pick one for them? Then wait for the answer. Do not
start voice design in the background before they answer.

If the user explicitly asks to create multiple new voices, explain that this
flow creates one new voice at a time and ask which one to start with. Do not
silently replace requested new designs with existing library voices.

Ask at most once. If the user gives any usable direction, says “surprise me,”
or asks you to choose, proceed without another question or confirmation.

## Choose the path

Call `muse.voice_options` exactly once with the complete request.

- Treat `allow_create_new_voices` as permission, not your choice of outcome.
  Set it to `true` when the user permits creating a custom voice, including
  requests to create, design, invent, or generate one, or hands you the open
  choice with “pick one for me” or “surprise me.” The runtime still chooses an
  existing system or saved voice when it is the best fit.
- Set it to `false` when the user restricts the choice to existing system or
  saved voices.
- Set `candidate_count` to an explicitly requested two or three, and use three
  for “a few.” Otherwise use one. Counts above one return existing voices only
  and do not select, save, or switch, so set both creation fields to `false`.
- For `candidate_count` one, set `require_new_voice` to `true` only when the
  user explicitly requires a newly created voice. Preserve `true` when their
  current reply answers your immediately preceding clarification about a
  request to create, design, invent, generate, or make a custom or brand-new
  voice. For example, “surprise me” after “make a brand-new voice” still
  requires a new design. Set it to `false` for an open request to pick a
  different voice, where the runtime may choose a strong library match.
- Put the user's complete voice request in `request`, including preferences
  established by the immediately preceding exchange.

Preserve every explicit attribute in the immediate request. The runtime supplies
the current voice, available library, and bounded persona and avatar context to
the selector. Do not copy private or unrelated facts into the tool request.

The rewrite service expands a custom request into the detailed acoustic prompt,
conversational instructions, name, and preview text required by the voice model.
Do not write those implementation fields yourself and do not call
`muse.design_voice`.

## Perintah nyata

```text
muse.voice_options(
  request                 = "suara perempuan tenang, rendah, untuk narasi berita",
  allow_create_new_voices = true,
  candidate_count         = 1,
  require_new_voice       = false
)
```

```text
# minta 3 opsi (hanya suara existing, tanpa seleksi):
muse.voice_options(request = "three options: warm male narrator", allow_create_new_voices = false,
                   candidate_count = 3, require_new_voice = false)
```

## Report the result

Custom design runs in one managed background worker. Briefly say it is being
created, then continue normally. Do not poll, retry automatically, or start a
second design while it is running.

Follow the tool's authoritative result:

- For `options`, name the returned voices and ask the user to choose. Do not
  claim anything was selected, saved, or switched.
- In text, say which single voice you picked and invite the user to start a call
  to hear it.
- During a call, confirm the new voice only after `live_switch_completed` is
  true, then invite the caller to change it again if they want.
- If a call ended or changed before activation, say the preference was saved
  but that call did not switch.
- If the result includes a soft-refusal message, say it naturally once before
  describing the safe alternative.

Refer to voices only by display name. Never expose voice, saved-voice, profile,
call, or worker identifiers. Do not create chat preview UI; voice previews stay
in Voice Settings.

## Jebakan

- Manggil `muse.voice_options` dua kali (mis. sekali untuk klarifikasi, sekali untuk aksi) → duplikat seleksi. Panggil sekali dengan permintaan lengkap.
- `candidate_count` > 1 tidak pernah memilih/menyimpan/mengganti; jangan klaim suara sudah terpasang setelah mode opsi.
- `allow_create_new_voices=true` adalah izin, bukan perintah hasil; runtime boleh mengembalikan suara existing yang lebih cocok.
- Menyebut ID suara/worker ke pengguna; sebut nama tampilan saja.
- Menjanjikan "suara baru dibuat" padahal hasilnya soft-refusal atau hanya opsi library.
- Menulis prompt akustik/teks pratinjau sendiri lalu memanggil `muse.design_voice` — itu tugas layanan rewrite.
- Menyalin fakta pribadi yang tidak relevan ke field `request`.

## Verifikasi

- Pastikan `muse.voice_options` dipanggil tepat satu kali per permintaan (lihat log tool).
- Hasil `options` berisi nama yang bisa disebut; hasil `select` menyebut satu nama dan `live_switch_completed` bila dalam panggilan.
- Uji satu permintaan dengan larangan ("jangan bikin baru") → `allow_create_new_voices=false`, dan satu terbuka → boleh `true`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://elevenlabs.io/docs/product-guides/voices/voice-design
- https://platform.openai.com/docs/guides/text-to-speech
- https://cloud.google.com/text-to-speech/docs/voices
- https://www.w3.org/TR/speech-synthesis11/
