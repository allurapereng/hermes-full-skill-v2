# Tools untuk Airdrop & Automation — Overview

## n8n (n8n-io/n8n)
**Apa:** Workflow automation self-host (Zapier open-source alternative)
**Star:** ~50k | **Bahasa:** TypeScript | **Install:** Docker / npm

### Kegunaan utama:
- **Otomatisasi multi-step** — ambil data → proses → kirim notif
- **Monitor airdrop** — scrape Twitter/Discord → cek eligibility → lapor ke Telegram
- **Buat airdrop** → BISA tp kurang optimal (ribet buat signing on-chain)
- **Clipper/AI video** → BISA BANGET (multi-step: cari topik → generate script → AI voice → upload YouTube/TikTok)

### Cara install:
```bash
docker run -d --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```

### Catatan:
- **BUKAN** bot/script executor — dia workflow orchestrator (otak), butuh script lain sbg tangan
- Ada file `.agents/` dan `AGENTS.md` di repo GitHub (untuk developer kontributor), tapi di Docker image TIDAK KEBAWA
- GAK ngaruh ke SOUL.md/konfig Hermes — install di folder sendiri, port sendiri

---

## browser-use (browser-use/browser-use)
**Apa:** Python library — AI agent yang bisa operasiin browser kayak manusia
**Star:** ~116k | **Bahasa:** Python | **Dep:** Playwright

### Kegunaan utama:
- **AIRDROP GAMECHANGER** 🔥 — buka web airdrop, klik claim, isi form, login wallet via browser
- **Upload video auto** — YouTube Studio, TikTok upload
- **Scraping yang anti-bot** — jalan pake browser beneran (bukan HTTP request doang)

### Cara kerja:
```python
# Lo bilang: "Buka site TitanX, login, cek eligibility, kalo ada klik claim"
# Dia: buka Chrome → navigasi → klik → screenshot → kirim hasil
```

### Batasan:
- Butuh display (X11/Virtual display di VPS: `xvfb-run`)
- MetaMask/Rabby extension — terbatas, kadang gak bisa otomatis
- CAPTCHA — perlu integrasi 2captcha service

---

## shadcn-ui (shadcn-ui/ui)
**Apa:** Komponen UI React (copy-paste, bukan npm install)
**Star:** ~124k | **Bahasa:** TypeScript | **Dep:** React + Tailwind + Radix

### Kegunaan utama:
- **Dashboard airdrop tracker** — tabel, card, chart, button
- **Panel kontrol bot** — start/stop bot, liat hasil, setting proxy
- **Admin panel** — manajemen wallet, report

### Kenapa populer:
- Bukan library — lo copy komponen ke project lo, lo pegang penuh kontrolnya
- Aksesible (Radix UI)
- Dark mode support out-of-the-box

---

## agency-agents (msitarzewski/agency-agents)
**Apa:** Template prompt AI agent siap pakai
**Star:** ~154k | **Bahasa:** Shell/Config

### Kegunaan utama:
- Template prompt buat berbagai peran AI (Frontend Wizard, Reddit Ninja, dll)
- Cocok buat generate konten, thread viral, script video
- Buat airdrop: lumayan buat bikin konten promosi

---

## codegraph (colbymchenry/codegraph)
**Apa:** Knowledge graph untuk codebase — scan semua file, bikin graph hubungan, kasih ke AI
**Star:** ~72k | **Bahasa:** C | **Dep:** Tree-sitter

### Kegunaan utama:
- Bikin AI paham project lo tanpa perlu baca file satu-satu
- Irit token — AI udah tau struktur code dari graph
- Cocok buat PROJECT BESAR (1000+ file), overkill buat bot kecil
- Support Claude Code, Codex, Gemini, Cursor, OpenCode, Hermes Agent

---

## Ringkasan Prioritas untuk Operator

| Tool | Rating Airorop | Rating Video Auto | Notes |
|:-----|:--------------:|:-----------------:|:------|
| **browser-use** | 🔥🔥🔥 GAMECHANGER | 🔥🔥 BAGUS | Prioritas #1 buat auto-claim |
| **n8n** | ⚠️ Sedang (monitor) | 🔥🔥🔥 KEREN | Prioritas utk workflow multi-step |
| **shadcn-ui** | ✅ Dashboard | ✅ Panel kontrol | Kalo bikin web dashboard |
| **agency-agents** | ⚠️ Lumayan | ✅ Bagus | Template prompt doang |
| **codegraph** | ❌ Skip | ❌ Skip | Kalo project gede aja |