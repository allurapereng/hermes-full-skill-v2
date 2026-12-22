---
name: telephony
description: "Use when provisioning Twilio numbers, SMS, or AI calls."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
tags: [telephony, twilio, sms, voice, vapi, bland]
triggers:
  - "buy a phone number for the agent"
  - "send an SMS from the agent number"
  - "place an AI phone call"
dependencies: [python3, twilio]
---

# Telephony — nomor, SMS, dan panggilan AI

Skill untuk tugas telepon praktis: panggilan keluar, SMS/MMS, nomor agen yang bisa dipakai ulang,
membaca pesan masuk lewat polling REST, dan menyimpan nomor antar sesi. Ini **bukan** gateway
telepon real-time; SMS masuk diambil lewat polling API Twilio.

## When to use

- User minta agen punya nomor sendiri untuk SMS atau panggilan.
- Perlu mengirim SMS/MMS atau menelepon dengan TTS / suara rekaman.
- Perlu membaca SMS masuk (OTP/notifikasi) tanpa webhook server.
- Perlu panggilan AI keluar via Bland.ai atau Vapi.

Bukan untuk: panggilan darurat, atau gateway inbound real-time dengan webhook. Untuk WhatsApp
pakai `whatsapp-cloud-api`; untuk email pakai `agentmail`/`himalaya`.

## Langkah kerja

1. **Cek state**: `python "$SCRIPT" diagnose` — provider siap, nomor tersimpan, checkpoint inbox.
2. **Simpan kredensial** ke `.env` Hermes: `save-twilio`, `save-bland`, `save-vapi` (jangan di chat).
3. **Cari nomor**: `twilio-search --country US --sms --voice` (filter area code/contains tersedia);
   beli dengan `twilio-buy <number>`, lalu `twilio-set-default <number>`.
4. **Kirim**: `twilio-send-sms --to +62... --text "..."` atau `ai-call --provider vapi --to ...`.
5. **Baca masuk**: `twilio-inbox --limit 20`; `--since-last --mark-seen` untuk hanya pesan baru.
6. **Panggilan**: `twilio-call --to ... --message "..."` (TTS) atau `ai-call` untuk agen suara;
   cek status dengan `twilio-call-status`.
7. **Verifikasi**: balas/echo untuk nomor uji, cek `diagnose` lagi, laporkan hasil tanpa menyimpan
   nomor pihak ketiga ke memori.

## Contoh

```bash
SCRIPT="$(find ~/.hermes/skills -path '*/telephony/scripts/telephony.py' -print -quit)"
python "$SCRIPT" diagnose
python "$SCRIPT" save-twilio ACxxxxxxxx xxxxxxxxxxxxxxxx
python "$SCRIPT" twilio-search --country US --sms --voice --limit 5
python "$SCRIPT" twilio-buy +14155550123
python "$SCRIPT" twilio-send-sms --to +14155550999 --text "Tes dari agen"
python "$SCRIPT" twilio-inbox --limit 20
python "$SCRIPT" vapi-import-twilio --save-env
```

## Edge case

- **Trial account**: hanya bisa ke nomor terverifikasi; tampilkan batas ini ke user.
- **2FA**: banyak layanan menolak nomor VoIP; jangan menjanjikan OTP berhasil.
- **Nomor dibeli di region salah**: capability (SMS/voice/MMS) berbeda per negara.
- **Inbox bukan real-time**: `twilio-inbox` polling; jangan mengklaim push.
- **Vapi tanpa nomor terimpor**: `vapi-import-twilio` dulu, baru `ai-call`.
- **Biaya**: panggilan/SMS berbayar per menit/pesan; sebut perkiraan sebelum batch.

## Guardrail (wajib)

- Konfirmasi ke user sebelum menelepon atau mengirim SMS.
- Jangan pernah menelepon nomor darurat.
- Jangan pakai telepon untuk spam, harassment, atau impersonasi.
- Jangan simpan nomor pihak ketiga ke memori Hermes; nomor milik agen boleh dipersist.
- Jangan menaruh token di argumen yang tercatat di riwayat shell.

## Kriteria selesai

- [ ] `diagnose` menunjukkan provider siap dan state tersimpan.
- [ ] Nomor agen ada di daftar owned dan tersimpan sebagai default.
- [ ] SMS terkirim dan status terkonfirmasi (bukan hanya exit 0).
- [ ] Inbox terpolls dan pesan baru terbaca.
- [ ] Tidak ada nomor pihak ketiga yang tersimpan di memori.

## Sumber

- https://www.twilio.com/docs/phone-numbers/api/availablephonenumber-resource — subresource Local/TollFree/Mobile, filter area code & capability.
- https://docs.vapi.ai/calls/outbound-calling — panggilan keluar tunggal/batch, scheduling.
- https://www.twilio.com/docs/sms/api/message-resource — list Messages dengan filter To/From/DateSent.
- https://www.twilio.com/docs/voice/api/call-resource — resource Call untuk panggilan langsung.

## Referensi

- `references/common-workflows.md`, `references/decision-tree-which-service-to-use.md`
- `references/provider-setup.md`, `references/files-and-persistent-state.md`
- `scripts/telephony.py`
