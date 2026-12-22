# Leonardo — jalur UTAMA untuk gambar & edit (perintah operator)

Urutan tetap: **Leonardo dulu (gambar baru dan EDIT) → Wiro/Seedream 5.5 kedua** bila token habis atau Leonardo
error berulang. Jangan membalik, dan jangan menyebut Leonardo kalau yang benar-benar jalan Wiro.

```
kunci     /root/.secrets/leonardo.key (0600) — jangan cetak, jangan taruh di argv/URL
akun      TheNeoData5066 · apiPaidTokens 13.378 · subscriptionTokens 8.209 · renewal 2026-12-27
skrip     scripts/leo_edit.py  (edit · sisa)
biaya     ±$0,046 per gambar (dibaca dari cost.amount pada respons generation)
model     Phoenix aa77f04e-3eec-4034-9c07-d0f619684628 (default skrip)
```

## Alur edit yang TERBUKTI (satu putaran, tanpa error)

```bash
python3 scripts/leo_edit.py sisa                      # cek token, tanpa membakar kredit
python3 scripts/leo_edit.py edit foto.png "photoreal 3D render, warm sunlight, keep the building" \
        -o hasil.png --strength 0.55 --width 640 --height 640
# → unggah OK (204) · init id … · generation … · biaya $0,0463 · OK hasil.png (155.233 B)
```

Langkah di baliknya (urutan ini yang harus diikuti kalau memanggil API sendiri):

1. `POST /api/rest/v1/init-image` `{"extension":"png"}` → `uploadInitImage{url, id, fields}`
2. **presigned POST multipart** ke `url`: setiap pasangan `fields` + `file=@gambar` (curl `-F`). `PUT` = 403.
3. jeda **±5 detik** — tanpa ini `init image unavailable`
4. `POST /api/rest/v1/generations` `{prompt, modelId, init_image_id, init_strength, width, height, num_images, alchemy:true}`
   → sukses = `sdGenerationJob.generationId` + `cost.amount`
5. poll `GET /api/rest/v1/generations/{id}` sampai `generations_by_pk.status == COMPLETE`
6. unduh `generated_images[0].url` dengan `curl -sSL -o`

## Transport: curl, bukan urllib

`urllib` dibalas **403** pada `POST/GET` API Leonardo dan pada `urlretrieve` hasil. Semua panggilan lewat
`subprocess.run(["curl", …])`. Ini kegagalan transport, bukan autentikasi — **jangan rotasi kunci** karena gejala ini.

## Bentuk v2 (alternatif, belum dipakai di jalur utama)

```
POST /api/rest/v2/generations
{ "model": "seedream-4.5", "parameters": { "prompt": "…", "width": 1440, "height": 1440, "quantity": 1,
   "guidances": { "image_reference": [ {"image": {"id": "<UPLOAD_ID>", "type": "UPLOADED"}, "strength": "MID"} ] } } }
```

Nama model sah di v2: `seedream-4.5`, `seedream-4.0`, `flux-dev`, `flux-schnell`, `phoenix-1.0`, `lucid-origin`.
`seedream-5.5` **tidak ada** di Leonardo (hanya di Wiro) — jangan menjanjikannya di provider ini.

## Jebakan lain

- Dua jenis token: `subscriptionTokens` untuk app web, `apiPaidTokens`/`apiSubscrTokens` untuk API. Cek `/v1/me`
  sebelum menyusun pipeline; 402 = token API habis, bukan kunci salah.
- `--strength` 0,1 = ikut asli, 0,9 = banyak berubah. Untuk "pertahankan objek, ubah gaya" pakai 0,45–0,6.
- Hasil model tidak otomatis lolos gerbang bounty: ukur byte, palet, dan keterbacaan di ukuran tampil sebenarnya.
