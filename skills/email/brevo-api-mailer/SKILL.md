---
name: brevo-api-mailer
description: "Use when SMTP ports are blocked and Brevo API works."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [email, brevo, api, smtp, vps, https]
triggers:
  - "VPS tidak bisa kirim email, port 25/465/587 diblok"
  - "kirim email lewat API Brevo"
  - "sender not valid / unrecognised IP pada Brevo"
dependencies: [curl atau node, akun Brevo + API key]
metadata:
  hermes:
    category: email
---

# Kirim email lewat API HTTPS Brevo (VPS port SMTP diblok)

Untuk VPS yang port keluar SMTP-nya diblok (umum di cloud: hanya 80/443), atau yang butuh
inbox nyata (Gmail/Hotmail) untuk OTP/unsubscribe/notif. Brevo dipakai lewat **HTTPS 443**,
bukan SMTP.

## When to use

- Butuh kirim email dari VPS tapi TCP ke 25/465/587/2525 gagal/timeout.
- Butuh relay bereputasi agar tidak langsung masuk Junk.
- Butuh panel untuk operator (tempel HTML) + CLI untuk bot.
- Perlu verifikasi pengiriman (`delivered`, bounce) lewat API.

**Bukan untuk:** membaca inbox user (`email/himalaya`); inbox milik agen (`email/agentmail`);
email transaksional dari dalam aplikasi yang port SMTP-nya terbuka (SMTP langsung lebih
sederhana); kampanye massal tanpa domain terautentikasi dan izin penerima.

## Langkah kerja

1. **Diagnosa port dulu.** Bandingkan 25/465/587/2525/443. Bila hanya 80/443 tembus, SMTP
   mustahil — pakai API HTTPS. Ingat: `smtp-relay.brevo.com:443` **terbuka TCP tapi bukan
   listener SMTP** (membalas `HTTP/1.1 408`).
2. **Cek akun dan kuota.** `GET /v3/account` → `plan[0].credits`, `creditsType` (gratis 300/hari).
3. **Pastikan pengirim boleh dipakai.** `GET /v3/senders` dan `GET /v3/senders/domains`.
   `sender not valid` = pengirim belum diverifikasi (Senders & IPs → Add a sender).
4. **Daftarkan IP.** Batasi IP Brevo sering memblokir: daftarkan **IPv4 dan IPv6** VPS di
   `https://app.brevo.com/security/authorised_ips`, atau matikan pembatasan. Uji `curl -4`
   dan `curl -6`; keduanya harus 200.
5. **Kirim.** `POST https://api.brevo.com/v3/smtp/email` dengan header `api-key` (bukan
   Bearer), body `{sender, to, subject, htmlContent, textContent?, replyTo?, cc?, bcc?, tags?}`.
   Sukses → `201 {"messageId": "..."}`.
6. **Verifikasi status, bukan hanya 201.** `GET /v3/smtp/statistics/events?limit=10&days=1&sort=desc`
   → cari `event:"delivered"`. `days`/`startDate` wajib; `?limit=10` saja membalas `{}`.
7. **Uji inbox nyata.** Kirim ke Hotmail → Show original → `spf=pass dkim=pass dmarc=pass`.

## Contoh

```bash
# 1) diagnosa: 443 vs SMTP
node -e "const net=require('net');const p=[25,465,587,2525,443];(async()=>{for(const x of p)console.log(x,await new Promise(r=>{const s=new net.Socket();let d=0;const f=t=>{if(!d){d=1;s.destroy();r(t)}};s.setTimeout(6000);s.on('connect',()=>f('TERBUKA'));s.on('timeout',()=>f('TIMEOUT'));s.on('error',e=>f(e.code));s.connect(x,'smtp-relay.brevo.com')}))})()"
curl -s -o /dev/null -w '%{http_code}\n' https://api.brevo.com/v3/account   # 401 = hidup

# 2) kirim (key dari env, jangan dari argumen)
curl -s -X POST https://api.brevo.com/v3/smtp/email \
  -H "api-key: $BREVO_API_KEY" -H "Content-Type: application/json" \
  -d '{"sender":{"name":"Bot","email":"bot@domainmu.com"},
       "to":[{"email":"user@example.com"}],
       "subject":"Tes","htmlContent":"<p>Halo</p>"}'

# 3) status pengiriman
curl -s "https://api.brevo.com/v3/smtp/statistics/events?limit=10&days=1&sort=desc" \
  -H "api-key: $BREVO_API_KEY" | jq '.events[] | {date,email,event,messageId}'
```

## Edge case

- **`unrecognised IP address`** walau key valid: daftarkan IPv4 **dan** IPv6 (atau matikan
  pembatasan IP). Ini penyebab paling sering.
- **401** key salah; **400 + `sender not valid`** pengirim belum diverifikasi; **402** kuota;
  **429** batas laju.
- **SMTP 443 "terbuka"**: bukan listener SMTP. Jangan simpulkan bisa SMTP dari TCP connect.
- **`EAUTH` di SMTP**: login formatnya `xxxxxxx@smtp-brevo.com` dan kunci = SMTP Key, bukan
  password akun.
- **From @gmail di-rewrite**: Brevo menulis ulang menjadi `nama@<accountId>.brevosend.com`
  karena gmail.com tidak bisa di-DKIM-sign Brevo → rawan Junk. Autentikasi domain sendiri
  (DKIM + SPF brevo-code + DMARC) lalu kirim dari `@domainmu`.
- **Banyak penerima**: `to` banyak alamat = satu email per alamat dari kuota. `messageVersions`
  maks 2000 penerima total, 99 per versi; `scheduledAt` UTC, toleransi ±5 menit.
- **Lampiran**: hanya URL absolut atau base64 + nama; daftar ekstensi terbatas (xlsx, pdf,
  png, jpg, zip, dll.).
- **Kuota habis di tengah**: hentikan dan laporkan; jangan loop retry 429.
- **HTTP polos panel (port 80)**: sandi lewat tanpa enkripsi; pakai sandi panjang unik atau
  bungkus TLS/Cloudflare Tunnel.

## Guardrail

- Jangan pernah mencetak API key ke stdout/chat/log; tampilkan `••••` + 4 digit terakhir.
- Ambil key dari config/env (config 0600), bukan argumen perintah atau file ter-commit.
- Jangan kirim ke daftar yang tidak opt-in; hormati unsubscribe dan kebijakan anti-spam.
- Jangan memakai `--simulasi`/dry-run untuk mengklaim email terkirim.
- Jangan menghapus bukti `messageId`/event; simpan secukupnya untuk audit.

## Kriteria selesai

- [ ] Diagnosa port menunjukkan SMTP tidak tersedia dan API HTTPS hidup.
- [ ] Pengirim terverifikasi; IP dikenali (IPv4 dan IPv6).
- [ ] Respons 201 dengan `messageId`, dan event `delivered` terbaca.
- [ ] SPF/DKIM/DMARC pass pada inbox nyata (bila klaim deliverability).
- [ ] Tidak ada kunci API di keluaran.

## Verifikasi

- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Catat masukan, perintah, dan keluaran nyata (3 baris cukup) sebelum menyebut selesai.
- Bandingkan hasil dengan kontrol sejenis; selisih yang tak terjelaskan = belum sah.

## Sumber

- https://developers.brevo.com/reference/send-transac-email.md — dibuka 2026-12-21
- https://developers.brevo.com/reference/get-email-event-report.md — dibuka 2026-12-21
- https://help.brevo.com/hc/en-us/articles/5740111683858-Authorize-and-block-IP-addresses-for-API-and-SMTP-security — dibuka 2026-12-21
