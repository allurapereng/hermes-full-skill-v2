---
name: boring-marketing-creative
description: "Use when producing campaign visuals and video ads."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [marketing, creative, video-ads, image, replicate, brand]
triggers:
  - "merencanakan aset kampanye: foto produk, video pendek, motion ad"
  - "memilih model gambar/video dan tier draft vs produksi"
  - "menyusun 3-5 varian gerakan lalu QA sebelum final"
  - "mengecek model registry dan biaya per draft/final"
metadata:
  hermes:
    category: software-development
---
# Boring marketing creative

## When to Use

- Plan and produce campaign visuals, product media and short advertising videos (product photo, product video, motion ads, social graphics, talking head).
- Butuh alur draft → pick → production dengan QA visual dan biaya terkontrol, bukan generate sekali jadi.
- Mau memeriksa model/tier yang tersedia di `references/MODEL_REGISTRY.md` sebelum membakar kredit produksi.
- Ingin memotong aset yang sudah disetujui menjadi postingan platform-native atau kampanye berbayar (lihat sibling skill di bawah).

- Bukan untuk: copy landing page/email (pakai `boring-marketing-direct-response-copy`), setup atau optimasi Meta Ads (pakai `boring-marketing-meta-ads`), atau analisis performa setelah iklan jalan (pakai `boring-marketing-performance-review`).

## Alur kerja

1. **Token:** cek `$REPLICATE_API_TOKEN` (env atau `.env`). Tidak ada → mode prompt-only, jangan pura-pura generate.
2. **Stack freshness:** bila `./brand/creative-stack.md` hilang atau lebih tua dari registry, jalankan `bash scripts/verify_models.sh`.
3. **Brand kit:** baca `./brand/creative-kit.md` (palet, mood, suara). Tidak ada → untuk aset sekali pakai boleh lanjut dengan default, sebutkan asumsinya.
4. **SOURCE FRAME:** mulai video dari still yang sudah disetujui bila memungkinkan (I2V lebih terkontrol dari T2V).
5. **DRAFT:** 3-5 varian gerakan di tier draft (720p, ~30 dtk, biaya draft), beda kamera/energi — bukan klon.
6. **PICK:** user memilih arah atau minta putaran draft lain.
7. **PRODUCTION:** regenerate pemenang di tier produksi, prompt skeleton sama, seed sama bila didukung.
8. **PREMIUM:** hanya atas permintaan "hero" eksplisit: trio premium paralel, QA semua, sajikan terurut. Jangan pernah naik ke premium diam-diam.
9. **QA:** unduh segera (URL mati ~1 jam); `Read` gambar atau ekstrak frame pertama/tengah/akhir via ffmpeg; beri skor 1-10 diam-diam terhadap rubrik brand kit; di bawah 7 → sebut kegagalannya dan perbaiki prompt itu, ~2 retry.

## Perintah nyata

```sh
test -n "$REPLICATE_API_TOKEN" && echo token-ok || echo "token kosong: prompt-only"
bash scripts/verify_models.sh                       # exit 0 semua model ada, 1 ada gagal, 2 setup
bash scripts/verify_models.sh | tail -20
python3 scripts/ad_library.py "coffee subscription" --limit 10 --no-download
python3 scripts/ad_library.py --help
```

```sh
# ekstrak frame untuk QA video
ffmpeg -y -i draft.mp4 -vf "select='eq(n,0)+eq(n,45)+eq(n,90)'" -vsync 0 frame-%02d.png
```

```js
// Replicate: buat prediksi (poll sampai status succeeded)
const r = await fetch("https://api.replicate.com/v1/models/{owner}/{model}/predictions", {
  method: "POST",
  headers: { Authorization: `Bearer ${process.env.REPLICATE_API_TOKEN}`, "Content-Type": "application/json" },
  body: JSON.stringify({ input: { prompt: "..." } }),
});
const out = await fetch((await r.json()).urls.get, { headers: { Authorization: `Bearer ${process.env.REPLICATE_API_TOKEN}` } });
console.log(await out.json());
```

## Pipeline ringkas

```
1. SOURCE FRAME   Best video starts from an approved still (I2V beats T2V).
2. DRAFT          3-5 motion variants on the draft tier (720p, ~30s).
                  Different camera moves / energies, not five near-clones.
3. PICK           User picks a direction (or asks for another draft round).
4. PRODUCTION     Regenerate winner(s) on the production role at full quality.
5. PREMIUM        ONLY on explicit "hero" request: premium trio in parallel.
```

## Model stack

- **Images.** GPT Image 2.6 (OpenAI): Flare untuk draft cepat, Sunburst untuk final dan edit konsisten.
- **Video.** Seedance 2.5 (ByteDance) lewat Higgsfield atau Replicate, bayar per pemakaian; role default di registry masih Seedance 2.0 sampai 2.5 diverifikasi.
- **Voiceover dan talking heads.** ElevenLabs untuk suara dan cloning.
- **Video ads cut in code.** HyperFrames (HeyGen, Apache-2.0): agen menulis komposisi HTML lalu render.
- **One key for many models.** Replicate: semua payload registry dan `verify_models.sh` memakai kunci ini.

## Sibling skills

- `/boring-marketing-content-atomizer`: potong aset yang disetujui jadi postingan platform-native (~10 min).
- `/boring-marketing-paid-ads`: bila ini sel matriks, bangun kampanye di sekitarnya (~15 min).
- `/boring-marketing-direct-response-copy`: copy landing page/email pendamping visual (~15 min).
- `/boring-marketing-performance-review`: setelah aset berjalan, petakan hasil ke sel.

## Jebakan

- Provider mati/sunset: cek `verify_models.sh` dan halaman model, jangan percaya 200 dari `GET /v1/models` saja (Sora 2 sudah dihapus).
- URL hasil Replicate kedaluwarsa ~1 jam — unduh langsung ke folder kerja.
- Draft yang memakai tier produksi menghabiskan biaya jauh sebelum arah dipilih.
- Prompt video yang mendeskripsikan adegan (bukan gerakan) menghasilkan video diam; tulis gerakan saja.
- Jangan mengirim URL publik/input yang belum disetujui ke provider; data pelanggan tetap di lingkup proyek.
- QA tanpa melihat gambar = klaim palsu; selalu buka berkas atau frame-nya.
- Naik ke trio premium tanpa permintaan "hero" melanggar batas biaya.

## Verifikasi

- `bash scripts/verify_models.sh` menunjukkan semua model registry ditemukan (atau laporkan yang gagal).
- Setiap aset final diunduh ke disk, dibuka/diperiksa, dan punya nama yang bisa ditemukan skill hilir.
- Skor QA minimal 7 atau daftar kegagalan + retry tercatat.
- Uji tanpa token: output harus mode prompt-only, bukan aset palsu.

## Rujukan

- references/MODEL_REGISTRY.md
- references/VISUAL_INTELLIGENCE.md
- references/ad-formats.md
- references/api-workflow.md
- references/hooks.md
- references/model-routing.md
- references/motion-ads-starter.html
- references/asli.md
- modes/product-photo.md, modes/product-video.md, modes/motion-ads.md, modes/social-graphics.md, modes/talking-head.md, modes/ad-creative.md
- scripts/ad_library.py, scripts/verify_models.sh

## Sumber

- https://github.com/boringmarketer/boring-marketing-skills
- https://github.com/boringmarketer/boring-marketing-skills/blob/main/skills/creative/SKILL.md
- https://replicate.com/docs/reference/http
