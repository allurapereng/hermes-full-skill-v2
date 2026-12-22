---
name: vps-onboarding
description: 'Use when a fresh VPS needs sudo, Hermes, or SSH fix.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [vps, onboarding, hermes, sudo, ssh, telegram, install]
triggers:
  - "VPS baru: sudo, user akun, Hermes belum jalan"
  - "apt Permission denied / lock file"
  - "SSH ke VPS baru timeout atau refused"
  - "bot Telegram Hermes belum menjawab"
dependencies:
  - akses root atau user dengan sudo
  - curl, git, build-essential
  - hermes installer (install.sh)
metadata:
  hermes:
    category: devops
---

# VPS Onboarding — Hermes & Bot Setup

## When to Use
VPS first-time setup: sudo, user accounts, Hermes bot fix.

- VPS baru belum punya Hermes atau bot Telegram belum menjawab.
- `apt` gagal karena lock/Permission denied, atau `sudo` belum dimengerti.
- SSH ke VPS baru timeout/refused dan perlu memisahkan server vs egress vs firewall.

- Bukan untuk: migrasi/backup penuh VPS (`vps-full-backup`), bersih-bersih disk (`vps-housekeeping-and-resource-audit`), atau akses layar lewat browser (`vnc-remote-screen`).

## Langkah kerja

1. Pastikan identitas dan hak akses: `id`, `sudo -n true` (atau `sudo -i`). Jangan menebak kredensial.
2. Pasang prasyarat: `sudo apt update && sudo apt install -y curl git build-essential`.
3. Pasang Hermes lewat installer resmi: `curl -fsSL https://hermesagent.com/install.sh | bash` (URL lama `hermes-agent.nousresearch.com/install.sh` juga masih 200 per 2026-12-21).
4. Cek hasilnya: `hermes --version` — baris `Install directory:` dan `Install method:` adalah sumber kebenaran layout (FHS vs git clone).
5. Jalankan `hermes setup` (portal login, provider, token Telegram dari @BotFather, allowed user, gateway systemd).
6. Verifikasi bot: `hermes config get telegram.enabled`, lalu `hermes gateway restart`, lalu kirim pesan nyata dari akun yang diizinkan.
7. Kalau SSH ke VPS baru gagal, ikuti bagian diagnosis 3 langkah di bawah sebelum mengubah firewall.

## VPS User Accounts (root vs ubuntu)

**VPS provider default = user `ubuntu`, BUKAN `root`.** Ini best practice, bukan masalah.

| Kenapa? | Akibat |
|---------|--------|
| Root punya akses total — satu typo hapus sistem | User biasa kena `Permission denied` |
| Hacker incer root login SSH — provider matiin | Root login langsung via SSH gak bisa |
| User `ubuntu` punya `sudo` | Tinggal tambah `sudo` di depan perintah |

**Akses root:**
```bash
sudo -i         # masuk shell root sementara
```

## Error `apt` + Permission Denied

```
E: Could not open lock file /var/lib/apt/lists/lock - open (13: Permission denied)
```

**Selalu pake `sudo`:**
```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y <package>
```

## Kirim Script ke Temen — JANGAN Copy-Paste Multi-line ke Terminal!

**Copy-paste script multi-line ke terminal akan gagal** — output teks tercampur command, muncul `syntax error near unexpected token ('`.

### Cara Bener:
```bash
# 1. Buat file dulu
nano install-hermes.sh

# 2. Paste seluruh script

# 3. Jalankan
chmod +x install-hermes.sh
sudo bash install-hermes.sh
```

### Atau jalanin SATU-SATU (tiap baris enter, tunggu selesai):
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git build-essential python3 python3-pip
curl -fsSL https://hermesagent.com/install.sh | bash
```

## Hermes v0.21+ — Layout & Tooling (FHS Install)

Hermes versi baru (≥ v0.21) pake **FHS layout** — beda dari versi lama:

| Item | Lokasi |
|------|--------|
| Kode | `/usr/local/lib/hermes-agent/` |
| Binary | `/usr/local/bin/hermes` |
| Venv | `/usr/local/lib/hermes-agent/venv/` |
| Config | `/root/.hermes/config.yaml` |
| API Keys | `/root/.hermes/.env` |
| Data | `/root/.hermes/sessions/, cron/, logs/` |
| UV binary | `/root/.hermes/bin/uv` |

**Hermes v0.21 pake `uv`, BUKAN `pip`!** Venv gak punya binary `pip` — install library pake:
```bash
# Dari path lengkap (setelah sudo -i):
/root/.hermes/bin/uv pip install <package>

# Atau kalo PATH udah ke-set:
uv pip install <package>
```

**Catat (diukur 2026-12-21):** installer `install.sh` mengisi `INSTALL_DIR="${INSTALL_DIR:-$HERMES_HOME/hermes-agent}"` (bisa dioverride `--dir` atau env `HERMES_INSTALL_DIR`) dan memasang `uv` pinned dari artefak rilis, bukan `uv` di PATH. Di box ini `hermes --version` melaporkan `Install directory: /root/.hermes/hermes-agent`, `Install method: git`, `v0.23.6`; biner uv-nya di `/root/.hermes/tools/uv-0.13.5-linux-x64/uv` (direktori berversi, cek dengan `command -v uv`). Jangan hardcode `/usr/local/lib/...` atau `/root/.hermes/bin/uv` tanpa cek `hermes --version` dulu.

```bash
hermes --version   # -> Install directory / Install method
hermes config path # kalau perlu lokasi config yang benar-benar dipakai
```

## Hermes — Install dari Official Installer

Gak usah install manual Node.js, Python, uv, dll. Installer handle semua:
```bash
curl -fsSL https://hermesagent.com/install.sh | bash
```

**Yang perlu di-preinstall cuma:**
```bash
sudo apt install -y curl git build-essential
```

## Hermes Telegram Bot — Setup via Wizard

**Cara paling gampang: pake setup wizard!**
```bash
hermes setup
```
Wizard akan minta:
1. Login Nous Portal (scan QR / device code)
2. Atau pilih provider lain (OpenAI, Gemini, dll)
3. Setup Telegram bot — token dari @BotFather
4. Atur allowed user IDs (kosongin aja kalo mau semua orang bisa)
5. Install gateway sebagai systemd service

**Selesai!** Bot langsung jalan.

## SSH ke VPS Baru Gak Bisa — Diagnosis 3 Detik

Ping hidup tapi port timeout/refused → pisahkan 3 kemungkinan SEBELUM nyerah:

1. **Server beneran hidup?** `ping -c 3 <ip>` — 0% loss = hidup.
2. **Diblok di LUAR atau di SINI?** Tes dari node eksternal (check-host.net API, lewat HTTPS jadi gak kena blokir egress):
   ```bash
   curl -s -H 'Accept: application/json' 'https://check-host.net/check-tcp?host=<ip>:22&max_nodes=2'
   # catat request_id, tunggu 6 detik:
   curl -s -H 'Accept: application/json' 'https://check-host.net/check-result/<request_id>'
   ```
   - Luar KEBUKA + lokal refused → **egress VPS lokal diblok provider** (UpCloud izinkan outbound cuma 80/443/8080 — port 22 keluar SELALU timeout dari VPS ini). Solusi: SSH target dipindah ke port 443 ATAU operator akses sendiri dari PC.
   - Luar refused → **sshd target gak listen** (cek console).
   - Luar timeout → **firewall panel provider block** (tambahin rule Allow TCP <port>).
3. **Password + key**: kalau password diberi operator, `sshpass -p '<pw>' ssh -p 443 ...` setelah jalurnya kebuka.

Detail resep egress/console: lihat langkah diagnosa di atas; berkas rujukan terpisah tidak disertakan.

## Cek Cepat — Urutan Diagnosis

```bash
# 1. Cek apakah ada model
hermes config get model.provider
hermes config get model.default

# 2. Install python-telegram-bot (pakai biner uv yang nyata di box)
UV=$(command -v uv || ls /root/.hermes/tools/uv-*/uv | tail -1)
"$UV" pip install python-telegram-bot

# 3. Cek config gateway
hermes config get telegram.enabled
hermes config get telegram.bot_token

# 4. Biarin semua orang chat
hermes config set telegram.allowed_chats "" --force
hermes config set gateway.allow_all_users true --force

# 5. Restart gateway
hermes gateway restart

# 6. Test — chat bot di Telegram
```

## Pitfalls

- **`pip` tidak ada di venv Hermes** — pakai `uv pip install` dengan biner uv yang ditunjuk installer; jangan `pip install` ke system Python.
- **Path instalasi beda antar metode.** FHS (`/usr/local/lib/hermes-agent`) hanya untuk installer yang memakai layout itu; clone git ada di `$HERMES_HOME/hermes-agent`. Cek `hermes --version` sebelum menulis path di skrip.
- **Copy-paste multi-baris ke terminal** memotong perintah di tengah (`syntax error near unexpected token ('`) — tulis ke berkas lalu `bash`.
- **`apt` lock** = perintah lain sedang jalan atau lupa `sudo`; tunggu prosesnya, jangan hapus lock file.
- **Gateway restart tanpa config lengkap** membuat bot diam; cek `telegram.enabled` dan `bot_token` dulu, baru restart.
- **Port 22 keluar bisa diblok provider**; kalau check-host dari luar bilang kebuka tapi lokal refused, itu egress, bukan sshd.

## Guardrail

- Jangan pernah menempel token/API key ke chat atau commit; taruh di `/root/.hermes/.env`.
- Jangan mengubah `PermitRootLogin` atau membuka password SSH hanya untuk mempercepat onboarding — pakai user `ubuntu` + `sudo`.
- Setiap perubahan konfigurasi gateway diikuti `hermes gateway restart` dan satu pesan uji nyata.
- Jangan menghapus berkas di `$HERMES_HOME` sebelum `vps-full-backup` membuat arsip.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `hermes --version` mengeluarkan versi + `Install directory` yang dicatat.
- [ ] `hermes setup` selesai; gateway aktif dan bot menjawab satu pesan nyata.
- [ ] Tidak ada `Permission denied` tersisa di langkah apt/instalasi.
- [ ] Diagnosis SSH (kalau relevan) menyebut lapisan yang salah: server, egress, atau firewall panel.

## Sumber

- https://hermesagent.com/docs/getting-started/installation — `curl -fsSL https://hermesagent.com/install.sh | bash`; jalur desktop/AppImage.
- https://hermesagent.com/docs — halaman docs yang dituju (dicek 2026-12-21).
- https://raw.githubusercontent.com/NousResearch/hermes-agent/main/README.md — README resmi.
- https://hermesagent.com/install.sh — skrip installer (HTTP 200; `INSTALL_DIR`, `HERMES_INSTALL_DIR`, `--dir`, uv pinned).
- https://hermesagent.com/docs — cek lokal 2026-12-21: `uv` ada di `/root/.hermes/tools/uv-*/uv`.
- https://hermes-agent.nousresearch.com/install.sh — URL lama, masih HTTP 200 per 2026-12-21.

## Detail references
- `references/vps-migration-backup-restore-drag-and-drop.md` — VPS Migration — Backup & Restore Drag-and-Drop
- `references/hermes-telegram-bot-7-diagnosis-kalo-masih-g.md` — Hermes Telegram Bot — 7 Diagnosis Kalo Masih Gak Mau
- `references/disk-management-15gb-vps.md` — berkas pendukung skill ini
- `references/hermes-telegram-bot-config-truth.md` — berkas pendukung skill ini
- `references/hermes-telegram-bot-first-setup.md` — berkas pendukung skill ini
- `references/tool-install-pitfalls-vps15.md` — berkas pendukung skill ini
- `references/provisioning-ssh-key-baru-per-vps.md` — Provisioning SSH Key Baru per VPS
