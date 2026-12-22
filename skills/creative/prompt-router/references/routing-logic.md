## Routing Logic

Yang dirutekan di sini adalah **dialek prompt**, bukan tool. Mesin eksekusinya Wiro/Seedream (utama) atau Leonardo (cadangan), kecuali user meminta eksekusi di tempat lain.

| Pemicu dari user | Dialek | Ciri prompt |
|---|---|---|
| "FLUX", natural language panjang | natural-language | kalimat deskriptif penuh, tanpa tag, tanpa bobot |
| "SDXL", "ComfyUI" | clip-tag hybrid | tag dipisah koma + deskripsi singkat, negative prompt |
| "Pony", "Illustrious", "embedding", "score_9" | tag + bobot | tag Danbooru, bobot `(tag:1.2)`, rating, kualitas token |
| "Animagine", "Anima", "Danbooru", "1girl" | tag anime | tag Danbooru kanonik, urutan: kualitas -> subjek -> aksi -> latar |
| "edit", "Qwen", "ganti X jadi Y" | instruksi terstruktur | kalimat perintah + daftar "pertahankan", "ubah" |
| "Krea", "real-time", "identity" | natural + identitas | deskripsi + blok identitas wajah/orang yang harus dipertahankan |
| "shot", "timecode", "miniMax", "H3" | shot list | per shot: nomor waktu, subjek, gerak kamera, cahaya, lensa |
| "LTX", "video pendek" | shot list ringkas | 1-3 shot, sebut durasi & gerak kamera |

Detail tiap dialek: `references/prompt-dialects.md`.

Bila pemicu tidak jelas: tanya **satu** hal (gambar atau video, dan gaya apa), lalu lanjut.

