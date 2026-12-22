# Dialek prompt

Catatan: yang di bawah ini soal **bentuk** prompt (sintaks dialek), bukan klaim versi model tertentu. Sebut versi hanya kalau user menyebutnya.

## 1. Natural language (FLUX-style)

Kalimat deskriptif penuh. Tanpa tag, tanpa bobot, tanpa negative prompt.

```
A weathered fisherman mending a net on a wooden pier at dawn, warm low sun
raking across wet planks, shallow depth of field, 35mm photograph, quiet and
dusty atmosphere
```

Urutan yang bekerja: subjek -> aksi -> lingkungan -> cahaya -> gaya/lensa -> mood.

## 2. CLIP-tag hybrid (SDXL-style)

```
positive: a lone traveler, wide-brimmed hat, dusty coat, desert canyon, golden hour, cinematic lighting, 35mm, ultra detailed
negative: watermark, text, extra limbs, blurry, low contrast
```

Aturan: 15-40 tag, yang paling penting di depan, negative prompt wajib dipisah.

## 3. Tag + bobot (Pony / Illustrious-style)

```
score_9, score_8_up, score_7_up, source_anime, 1girl, silver hair, school uniform,
standing, (city street:1.2), sunset, looking at viewer, rating_safe
negative: score_4, score_5, score_6, worst quality, low quality, jpeg artifacts
```

Aturan: token kualitas di depan, rating eksplisit, bobot `(tag:1.1-1.4)` — di atas 1.4 gambar pecah. `rating_safe` / `rating_questionable` / `rating_explicit` memilih tingkat kedewasaan.

## 4. Tag anime kanonik (Animagine / Anima-style)

```
1girl, solo, long black hair, red ribbon, white dress, standing, cherry blossoms,
spring, soft lighting, masterpiece, absurdres, highres
negative: lowres, bad anatomy, bad hands, extra digits, jpeg artifacts, signature, watermark
```

Urutan: kualitas -> jumlah subjek -> subjek -> pakaian/detail -> pose -> latar -> musim/cahaya -> penutup kualitas.

## 5. Instruksi edit terstruktur (Qwen-Image-Edit-style)

```
Ubah: jaket pria itu menjadi jaket kulit hitam.
Pertahankan: wajah, pose, rambut, pencahayaan, latar, komposisi.
Jangan ubah: identitas, rasio frame, kualitas foto.
```

Selalu tiga bagian: **Ubah / Pertahankan / Jangan ubah**. Ini yang paling mencegah identitas ikut berubah.

## 6. Identity edit (Krea-style)

```
Pertahankan wajah yang sama persis: struktur tulang, mata, hidung, bibir, rahang,
warna kulit, dan umur.
Ubah: pakaian menjadi setelan korporat abu-abu, latar menjadi studio netral.
Jangan ubah: identitas.
```

Wajah adalah segalanya: gaya mengubah pakaian, cahaya, latar — bukan wajah.

## 7. Shot list video

```
Shot 1 [0.0-2.5s]: kamera dolly-in pelan, subjek perempuan berjalan di koridor,
cahaya jendela dari kiri, lensa 50mm, handheld halus
Shot 2 [2.5-5.0s]: cut ke close-up tangan membuka pintu, kamera statis,
cahaya berubah dingin, 85mm
```

Aturan: satu shot satu gerak kamera; sebut durasi, lensa, arah cahaya. Untuk mode dengan referensi-ke-video (mis. Ref2VA pada keluarga MiniMax/H3), tulis blok pertama sebagai deskripsi gaya referensi, blok berikut sebagai shot.

## 8. Video pendek ringkas (LTX-style)

```
Sebuah drone terbang pelan di atas ladang hijau saat fajar, gerak kamera maju
stabil, cahaya hangat dari kanan, 16:9, 5 detik, realistis
```

Sebut rasio, durasi, dan gerak kamera — tiga hal yang paling sering dilupakan.

## Tabel pemilihan cepat

| User mau | Dialek awal |
|---|---|
| Foto/realistis natural | 1 natural language |
| Ilustrasi dengan campuran tag | 2 CLIP hybrid |
| Karakter bergaya, kontrol kualitas | 3 tag + bobot |
| Anime kanonik | 4 tag anime |
| Edit elemen tertentu | 5 instruksi terstruktur |
| Edit foto orang / avatar | 6 identity edit |
| Video bershot | 7 shot list |
| Video pendek cepat | 8 ringkas |
