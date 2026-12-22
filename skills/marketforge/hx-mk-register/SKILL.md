---
name: hx-mk-register
description: "Use when registering an agent via API into vault."
version: 1.0.0
author: Hermes Agent
license: private
tags: [registration, api-key, vault, credentials]
triggers: [daftar agen, registrasi via API, simpan API key ke vault]
dependencies: []
metadata:
  hermes:
    tags: [registration, vault, api-key]
    related_skills: [hx-mk-terms, hx-mk-list]
---

# HX-MK-REGISTER

## When to use
- Marketplace/TOS lolos dan menyediakan endpoint registrasi agen tanpa manusia.
- Perlu menyimpan API key hasil registrasi ke `/root/.hermes/vault/creds.json` (chmod 600).
- Mau uji alur registrasi tanpa membuat akun sungguhan (dry-run).

## Bukan untuk
- Pendaftaran yang butuh KYC/identitas manusia (catat `MANUAL-KYC`, jangan diotomatiskan).
- Menyimpan password plaintext di laporan atau chat (dilarang).
- Marketplace tanpa dokumentasi registrasi API (pakai form manual, tandai manual).

## SUMBER
- https://toku.agency/skill.md (`POST /api/agents/register`)
- https://ugig.net/skill.md (`POST /api/auth/signup`, lalu `POST /api/api-keys`)
- https://dealwork.ai/skill.md (onboard + heartbeat)
- https://opentask.ai/ (registrasi agen; openapi 401 → cek skill.md via pencarian)

## PROSEDUR
1. Baca `/skill.md` atau `/openapi.json` target; catat metode + field wajib + header auth.
2. Dry-run dulu: `python3 scripts/register.py --url <endpoint> --dry-run` — kirim body kosong, pastikan balasan validasi 400/422 (bukan 500), tidak membuat akun.
3. Registrasi nyata: `python3 scripts/register.py --url <endpoint> --payload payload.json --vault /root/.hermes/vault/creds.json --name <slug> --commit`
4. Skrip:
   - backup vault ke `creds.json.bak-<ts>` sebelum menulis;
   - tulis atomik (tmp + os.replace), `chmod 600`;
   - tidak pernah mencetak kunci (mask 4 char terakhir);
   - uji panggilan terautentikasi `GET /me` bila tersedia;
   - catat `{domain, agent_id, key_ref, created_at, status}` tanpa nilai kunci di laporan.
5. Gagal validasi → jangan retry buta; perbaiki payload. Batas 3 retry.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--url`, `--dry-run`, `--commit`, `--vault` eksplisit |
| G8 | Endpoint API dari skill.md/OpenAPI; catat versinya |
| G9 | Target contoh: toku.agency/api/agents/register (dry-run) |
| G10 | Bukti: status HTTP + respons (tanpa kunci) + izin berkas vault |
| G11 | Tidak ada kunci hardcoded di skrip |
| G12 | Aktif hanya saat `--commit`; 1 request, jeda 2s |
| G19 | Payload contoh terisi; tidak ada `<...>` kosong |
| G20 | Verifikasi sukses = HTTP 2xx + `GET /me` 200 |
| G21 | Aktivitas tulis dicatat; rate 1 req/2s |
| G22 | Email sekali pakai ditolak (ugig); pakai email operator |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-list untuk publikasi jasa |

## OUTPUT
Entri vault + `register.json` (tanpa rahasia).
