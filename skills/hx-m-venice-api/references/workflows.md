# Alur siap pakai

## Set gambar produk

1. Kumpulkan: foto produk (URL publik atau `data:`), cue brand, tujuan tiap shot (menentukan rasio).
2. Model edit: `GET /models?type=inpaint`; default `firered-image-edit`. Resolusi/rasio dari model.
3. Satu `/image/edit` per shot, prompt pola "ubah X, pertahankan produk/label/warna":

| Shot | Pola prompt |
|---|---|
| Packshot studio | latar putih mulus, cahaya studio lembut, bayangan halus, produk tetap |
| Lifestyle | meja marmer tersinari matahari, tanaman blur, cahaya pagi, produk tetap |
| Flat lay | top-down di linen + properti serasi, produk tetap |
| Hero banner | subjek di sepertiga kanan, ruang kosong kiri untuk headline, warna brand |
| Musiman | adegan musim dingin, lampu hangat, salju di luar jendela, produk tetap |

4. Bandingkan tiap hasil dengan asli: teks label, logo, bentuk, warna, proporsi. Ulangi yang melenceng.
5. Rasio kanal: `1:1` marketplace · `4:5` feed · `9:16` stories · `16:9`/`21:9` hero.
6. `background-remove` untuk PNG transparan; `upscale` (2–4, `creativity` rendah) hanya untuk pilihan akhir.

Biaya: 5 shot + cutout + 2 upscale = 8 call; umumkan sebelum mulai.

## Thumbnail / cover

1. Mulai dari isi video, satu ide (hasil/kontras/pertanyaan/emosi); jangan janjikan yang tak ada.
2. Rasio: `16:9` YouTube · `9:16` Shorts/Reels/TikTok · `1:1` podcast/kursus.
3. Teks 3–5 kata. Dalam gambar: model yang bagus merender teks, kata dalam tanda kutip, periksa ejaan. Atau kosongkan ruang dan tempel teks di editor (lebih aman).
4. Wajah: hanya dengan foto/izin; gabung via `/image/multi-edit`.
5. `variants: 3–4` dalam satu call; subjek berani, kontras tinggi, latar bersih.
6. Perbaiki dengan `/image/edit` ("gelapkan latar", "naikkan kontras wajah"). Lihat pada ukuran kecil — tak jelas = sederhanakan.

## Explainer 30–90 detik

`chat` (skrip + rencana adegan) → `image/generate` (still opsional) → `video/quote`+`queue`+`retrieve` (klip per adegan) → `audio/speech` (narasi) → `audio/quote`+`queue` (musik) → rakit `ffmpeg`.

- Narasi pendek; kalimat panjang memaksa adegan panjang.
- Model & rasio sama untuk semua adegan (join menskalakan ke klip pertama).
- Buang audio klip dengan `-an` kecuali adegan butuh.
- Simpan skrip, prompt, seed, `queue_id` per proyek agar satu adegan bisa diulang.
- Quote seluruh proyek dulu; sebut tiap retake ditagih.

## Voiceover / audio

1. Skrip kalimat pendek, 1–2 paragraf per call.
2. Daftar voice dari `GET /models?type=tts` → `model_spec.voices`; pilih model + voice.
3. `/audio/speech` dengan `input`,`model`,`voice`; `speed`/`response_format` opsional sesuai dukungan.
4. Voice khusus: kloning dulu (`/audio/voices`, izin pemilik), pakai handle `vv_…` dengan `model` sama.
5. Musik/SFX: `quote` → `queue` → poll 2–5 s → `retrieve` → simpan byte. Lirik: `lyrics_prompt` atau `lyrics_optimizer` (jangan keduanya). Instrumental: `force_instrumental`.

## Simpan berkas

Alat MCP mengembalikan media inline; untuk disk pakai REST + `--output`/decode base64, lalu cek status `200` **dan** header `x-venice-is-content-violation` sebelum memakai berkas. `/image/edit`,`multi-edit`,`upscale`,`background-remove`, `/video/retrieve`, `/audio/retrieve` mengembalikan byte; error body mendarat di berkas yang sama — cek status dulu.
