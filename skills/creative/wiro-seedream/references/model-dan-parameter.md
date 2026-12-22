# Model & parameter Wiro yang dipakai (seedream)

Sumber: `https://wiro.ai/models/bytedance/<slug>/llms.txt` — tiap halaman model menerbitkan endpoint, parameter,
default, dan contohnya. Kalau parameter berubah, halaman itulah yang benar, bukan berkas ini.

## Slug model

| slug | untuk |
|---|---|
| `bytedance/seedream-5-5` | default: teks→gambar dan edit instruksi, 1k/1.5k/2k |
| `bytedance/seedream-5-5-advanced` | kualitas lebih tinggi, lebih lambat/mahal |
| `bytedance/seedream-5-5-layerize` | memecah gambar jadi lapisan (layer) |
| `bytedance/seedream-5-5-uncensored[-advanced]` | versi tanpa filter (tetap tunduk pada aturan platform) |

## Parameter `seedream-5-5`

```
inputImage    file/URL — opsional; satu gambar untuk diedit. Tanpa ini = teks→gambar
prompt        teks — wajib
resolution    1k | 1.5k | 2k                (default 1k)
aspectRatio   auto, 1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 5:4, 4:5, 21:9, 9:21
background    auto | transparent | opaque    (transparent = PNG untuk stiker/ikon)
outputFormat  jpeg | png                     (default jpeg)
watermark     false | true                   (default false)
callbackUrl   opsional — Wiro POST ke URL ini saat tugas selesai
```

Respons `Run`: `{"result": true, "taskid": "...", "socketaccesstoken": "..."}`.
Status akhir yang berarti selesai: `task_postprocess_end`; gagal: `task_fail`/`task_error`/`task_cancel`.
`totalcost` = harga daftar, `chargedcost` = yang benar-benar ditagih setelah diskon.

## Pola prompt yang bekerja (diuji di VPS ini)

```
Ilustrasi berita (flat, untuk kartu 235–320 px)
  "flat vector editorial illustration of <objek>, two-colour blocking navy and red on cream,
   thick clean shapes, no gradients, no shadows, no lettering, centred, generous margin"

Sprite / tile 16-bit
  "16-bit pixel art sprite of <objek>, 32x32 grid, 16 colours or fewer, hard edges, no anti-aliasing,
   transparent background, front view"

Hero halaman / dashboard
  "wide editorial hero image, <suasana>, muted palette, soft light, depth by layers,
   room on the left for headline text, no lettering"

Edit foto (instruksi harus menyebut yang DIPERTAHANKAN)
  "keep the person's face, pose and clothing exactly; replace the background with <...>;
   match the light direction; do not change the face"

Hapus teks dari gambar
  "remove all lettering, numbers and captions; keep every shape and colour otherwise identical"
```

## Kalau hasilnya meleset

1. Satu variabel per percobaan: ganti `aspectRatio` dulu, lalu `resolution`, baru prompt.
2. Untuk konsistensi antar-gambar, jangan mengandalkan prompt saja — pakai gambar pertama sebagai `--image`
   dan minta "same character, same palette".
3. Biaya $0.028 per gambar: simpan hasil dan hash-nya; jangan mengulang generasi untuk variasi kecil —
   lakukan variasi dengan PIL (crop, quantize, sharpen) yang gratis dan deterministik.
