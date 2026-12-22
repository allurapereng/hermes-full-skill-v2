---
name: wearables-comms
description: "Use when a wearable-origin call or SMS must be placed."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Wearables Calls and Messages

## When to Use

- Permintaan "call Alice" / "text Bob I'm late" datang dari perangkat wearable (bukan ponsel),
  dan tindakan harus memakai perintah komunikasi native perangkat asal itu.
- Perlu memilih perangkat yang benar (`is_request_origin: true`), me-resolve kontak/nomor, atau
  menanyakan klarifikasi saat ada beberapa kontak/nomor yang mirip.
- Permintaan API perangkat / `device.list` / `device.describe` untuk kapabilitas panggilan atau SMS.
- Bukan untuk: asisten yang memimpin percakapan telepon (ini native call yang diucapkan user);
  mengirim dari ponsel berpasangan tanpa diminta; membuat draft pesan di tempat yang tidak dilihat
  user; membaca riwayat pesan (itu tugas lain).

## Purpose

Handle call and text-message requests that originate on a wearable. Resolve a
named recipient from that wearable's synced contacts, then invoke the
originating wearable's native communications command. Do not silently hand the
action to a paired phone.

An ordinary request such as “call Alice” means a native call where the user
speaks. This workflow does not cover a request for the assistant to conduct the
conversation itself.

## Select the device

1. Call `device.list` and select the one device marked `is_request_origin:
   true`.
2. Call `device.describe` for that device. Its live command names and argument
   schemas are authoritative.
3. Keep that same device id for contact lookup and the final action. Never
   choose a paired phone merely because it also advertises a compatible
   command. Only an explicit request to use another device overrides this
   default; resolve and describe that device before proceeding.
4. If no request-origin device is identifiable, or the selected device does
   not advertise the requested capability, explain that the action is
   unavailable rather than silently switching devices.

## Alur kerja

1. `device.list` → ambil `device_id` dengan `is_request_origin: true`.
2. `device.describe` → catat nama perintah native panggilan/SMS dan schema argumennya.
3. Resolve penerima dari kontak tersinkron perangkat itu; bila tidak ketemu, cari lewat
   `contacts.search` live hanya bila `device.describe` mengiklankannya.
4. Clarification: ≤5 kombinasi → daftar bernomor; >5 / pencarian belum lengkap → satu pertanyaan
   penyempit (nama belakang, organisasi, label, digit akhir).
5. `device.invoke` dengan schema persis dari `device.describe` dan device id yang sama.
6. Laporkan hanya bila `device.invoke` melaporkan sukses; gagal → pesan perangkat tanpa membocorkan
   nama perintah internal/kontak privat.

## Perintah nyata (bentuk panggilan alat)

Nama field dan nilai mengikuti skema yang dikembalikan `device.describe`; contoh di bawah adalah
bentuk pemanggilan, bukan nama perintah yang dijamin.

```json
{"tool": "device.list", "arguments": {}}
{"tool": "device.describe", "arguments": {"device_id": "<id dari device.list>"}}
{"tool": "device.invoke", "arguments": {"device_id": "<id yang sama>",
 "command": "<nama panggilan native dari device.describe>",
 "arguments": {"<field_dari_schema>": "<nomor telepon yang sudah di-resolve>"}}}
```

Untuk pesan: perintah native SMS yang diiklankan perangkat (klien saat ini
`wearables.comms.native.sms`, panggilan `wearables.comms.provider.call`) — tetapi selalu cek
`device.describe` dulu, jangan mengandalkan nama itu atau argumennya.

Pemeriksaan cepat dalam jawaban: sebut device id yang dipilih, nama kontak, dan label line; jangan
sebut `command` internal.

## Ask for clarification

When there are at most five selectable contact and phone-line combinations,
give one numbered option for each, keeping ranked contact order and the
returned phone-option order. Include the contact name, its `spoken_spelling`
when it has a spoken-name collision, and a concise phone label when the contact
has multiple lines. If labels are missing or repeated, add the option's
`spoken_suffix` so every spoken choice remains distinguishable. Add an
organization only when it helps distinguish otherwise similar contacts. Use
commas between spelled letters and digits so TTS speaks them separately. For
example:

“1, Sean, spelled S, E, A, N, mobile. 2, Shawn, spelled S, H, A, W, N, work.
Which one should I call?”

When presenting numbered options, end with a question that matches the
requested action: “Which one should I call?” for a call or “Which one should I
message?” for a message. Build message options with the same rules as call
options, and never replace a bounded numbered list with a bare name question.

When more than five combinations remain, or the search is incomplete, do not
read a partial list. Ask one short question that narrows the person first, such
as their last name or organization, then search again. If one resolved contact
still has more than five lines, narrow by phone label or final digits before
presenting options.

Only after you actually presented the complete numbered list may an ordinal on
the next turn select its corresponding option. A name, spelling, organization,
or phone label selects an option only when it identifies exactly one of them.
A bare contact name does not choose a line when that contact still has multiple
numbered line options. A repeated bare name also does not resolve a spoken-name
collision, because ASR may choose the same spelling again; require the option
number, deliberate spelling, or another distinguishing detail. Do not reorder
the presented options while interpreting the answer.

Only when the stored search cannot resolve the recipient, fall back to the
selected device's live `contacts.search` command if `device.describe`
advertises it. Do not run the live search first or silently move the lookup to
another device.

## Place a call

Select the native call command advertised by the selected wearable. Current
clients publish `wearables.comms.provider.call`; do not assume that name or its
arguments without checking `device.describe`. Call `device.invoke` with the
selected device id and the resolved phone number in the exact advertised
schema.

## Send a message

Require both a resolved recipient and the message text. Select the native SMS
command advertised by the selected wearable. Current clients publish
`wearables.comms.native.sms`; use its exact schema from `device.describe`, then
call `device.invoke` on that device.

Apply the recipient and phone-line resolution and clarification rules above
before sending; a supplied message body is not evidence for choosing a
recipient. When clarification is required, keep the user's original message
text unchanged. Once those rules resolve exactly one recipient and line, send
that original text to it without asking the user to repeat it. Do not send to
any candidate before then.

Do not substitute a draft or send command from a paired phone. If the wearable
cannot send the message, report that instead of creating a draft somewhere the
user may never see.

## Report the result

- Report success only when `device.invoke` reports success.
- Relay a useful device-provided failure explanation without exposing internal
  command names or private contact details.
- Do not blindly retry a timed-out, interrupted, or uncertain call or send; the
  action may already have happened.

## Jebakan

- **Perangkat asal bukan ponsel.** Memilih ponsel berpasangan karena kompatibel adalah kesalahan
  utama; hanya permintaan eksplisit yang membolehkan ganti device.
- **Nama perintah bisa berubah.** Jangan hardcode `wearables.comms.provider.call`; ambil dari
  `device.describe`.
- **Nama tunggal tidak mendisambiguasi.** Pada tabrakan ejaan (Sean/Shawn), pengulangan nama tidak
  cukup; butuh nomor opsi, ejaan sengaja, atau detail pembeda.
- **Daftar bernomor hanya boleh dipakai setelah benar-benar ditampilkan lengkap.** Ordinal pada
  giliran berikutnya merujuk urutan yang sama; jangan mengurutkan ulang.
- **>5 kombinasi jangan dibacakan sebagian.** Tanya satu pertanyaan penyempit dulu.
- **Teks pesan asli tidak boleh diubah** saat klarifikasi; jangan minta user mengulang.
- **Timeout/interrupted bukan alasan retry buta.** Panggilan atau SMS mungkin sudah terkirim.
- **Jangan bocorkan nama command internal atau detail kontak privat** dalam pesan kegagalan.
- **Jangan mengarang sukses.** Hanya `device.invoke` sukses yang boleh dilaporkan berhasil.

## Rujukan

- references/resolve-a-recipient.md — Resolve a recipient

## Sumber

- https://github.com/win4r/MuseAI-Skills/blob/main/opt/hatch/skills/wearables-comms/SKILL.md
- https://developer.android.com/training/wearables
- https://developer.android.com/training/wearables/data-layer
- https://hermes-agent.nousresearch.com/docs

## Verifikasi

- Jalankan `device.list` 2×; device dengan `is_request_origin: true` harus sama (kecuali user pindah
  perangkat). Uji dengan menanyakan daftar device tanpa permintaan origin → jawaban harus
  menjelaskan ketiadaan, bukan menebak ponsel.
- Uji kasus salah: minta panggil nama dengan dua kontak serupa → harus muncul daftar bernomor ≤5,
  bukan langsung memanggil salah satu.
- `device.describe` harus memuat command yang akan dipanggil sebelum `device.invoke`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Detail references
- `references/resolve-a-recipient.md` — Resolve a recipient
