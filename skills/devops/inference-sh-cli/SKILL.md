---
name: inference-sh-cli
description: 'Use when jalankan app AI lewat CLI belt/infsh.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, cli, inference, ai-apps, media, belt]
triggers:
  - infsh app run
  - belt app run
  - inference.sh CLI
  - generate image video cloud
  - app store inference
dependencies:
  - curl
  - belt-cli
metadata:
  hermes:
    category: devops
---

# inference.sh / inference shell CLI

Menjalankan app AI pra-bangun (image, video, audio, text, search, 3D) di cloud tanpa GPU sendiri.
Platform ini kini bermerek **inference shell**; CLI-nya bernama **`belt`** dan masih memasang alias
`infsh`. Semua perintah dijalankan lewat tool terminal.

## When to use

- User minta generate gambar/video/audio di cloud lewat satu CLI (FLUX, Seedream, Veo, Wan, OmniHuman).
- User menyebut `inference.sh`, `infsh`, atau `belt`, ingin app AI tanpa mengurus API key tiap vendor.
- Butuh AI search (Tavily/Exa), avatar/lipsync, atau 3D generation dari katalog app.
- Perlu skill/MCP/agent di platform yang sama (`belt skill use`, `belt mcp add`).

Bukan untuk: job GPU training jangka panjang (pakai `modal`/`lambda-labs`), instalasi model lokal
(pakai `serving-llms-vllm`/`llama-cpp`), atau bila butuh kendali penuh atas endpoint provider.
Untuk pipeline media berulang dengan kendali penuh, pakai SDK/API provider langsung.

## Langkah kerja

1. Cek terpasang: `belt me` (atau `infsh me`). Jika belum:
   `curl -fsSL https://cli.inference.sh | sh` lalu `belt login` (atau set `INFSH_API_KEY`).
2. **Cari app dulu** — jangan menebak ID: `belt app search "image generation"`, `belt app search flux`.
3. Jalankan app dengan ID persis: `belt app run <maker>/<app> -i '{"prompt":"..."}'`.
4. Untuk file lokal, berikan path di input JSON (CLI mengunggah otomatis bila didukung app).
5. Parse output JSON; ambil URL media (atau path), lalu tampilkan ke user.
6. Catat app ID + versi/parameter; untuk pemakaian berulang simpan perintah di skrip.

## Contoh

```bash
# Install + cek akun
curl -fsSL https://cli.inference.sh | sh
belt login
belt me

# Cari app (jangan menebak nama)
belt app search "image generation"
belt app search video

# Image (contoh dari dokumentasi resmi)
belt app run pruna/flux-dev -i '{"prompt": "a cat"}'

# Gaya app populer (ID dapat berubah, verifikasi lewat app search)
belt app run falai/flux-dev-lora -i '{"prompt": "sunset over mountains", "num_images": 1}'
belt app run google/veo-3-1-fast -i '{"prompt": "drone shot of coastline"}'
belt app run bytedance/seedance-1-5-pro -i '{"prompt": "dancing figure", "resolution": "1080p"}'

# Skill & MCP di platform yang sama
belt skill use my-org/my-skill
belt mcp add github
```

## Edge case

- **Nama CLI berubah** → `belt` adalah nama baru; alias `infsh` masih dipasang installer. Bila perintah
  lama gagal (mis. `app list --search`/`--input`), pakai `belt app search` dan `-i`.
- **App ID berubah/tidak ada** → selalu `belt app search`; katalog bertambah dan sebagian app dihapus.
- **Auth gagal** → `belt login` ulang atau cek `INFSH_API_KEY`; jangan menempelkan key di argumen perintah.
- **Job lama (>60 detik)** → video bisa 30–120 detik; beri timeout terminal cukup dan beri tahu user.
- **JSON input salah** → `-i` menerima string JSON; escape kutip dengan benar atau pakai file/heredoc.
- **Output media tidak tampil** → ambil URL dari JSON dan sajikan; jangan berasumsi URL selalu ada.
- **Biaya** → app pay-per-run; jalankan `--help`/cek pricing sebelum batch besar.

## Guardrail

- Jangan menebak app ID atau endpoint; verifikasi dengan search.
- Jangan mencetak API key di log/chat; gunakan env var.
- Batasi jumlah gambar/video per panggilan sesuai permintaan user; jangan loop tanpa batas.
- Simpan hasil ke folder kerja dan cek ukuran/format sebelum ditampilkan.

## Kriteria selesai

- `belt me` (atau `infsh me`) exit 0 dan menampilkan akun.
- Perintah `belt app run` mengembalikan output yang memuat URL/path media yang bisa dibuka.
- App ID yang dipakai tercatat; biaya/waktu proses wajar untuk permintaan.

## Reference Docs

- `references/authentication.md`, `references/app-discovery.md`, `references/running-apps.md`,
  `references/cli-reference.md`

## Sumber (dibuka saat run)

- https://inference.sh/llms.txt (CLI `belt`, alias `infsh`, `belt app search/run`, `-i`, SDK)
- https://cli.inference.sh (skrip installer: manifest dist.inference.sh, alias `belt infsh`)
- https://inference.sh/docs/apps/running (render halaman; detail markdown di `/docs/apps/running.md`)
- https://inference.sh/docs/apps/overview

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
