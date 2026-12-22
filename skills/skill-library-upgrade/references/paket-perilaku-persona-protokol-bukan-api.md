## Paket PERILAKU (persona/protokol), bukan API

Isinya aturan gaya, alur kerja, dan larangan — bukan endpoint. Tetap dipasang sebagai skill, dengan tiga penyesuaian:

1. **Judul pemicu diterjemahkan, isi tidak.** Badan boleh berbahasa Indonesia; yang wajib literal cuma heading pemicu:
   `## When to Use — kapan dipakai` (glosarium setelah em dash tidak mengganggu `skill_lint`, judul murni Indonesia
   mengganggu).
2. **Petakan nama alat runtime asal ke alat di sini, jangan disalin buta.** Paket menyebut `spawn_subagent`,
   `generate_image`, `web search`, `motif/leaf` framework lain. Ganti ke `delegate_task`, `wiro_image.py`/Venice,
   `web_search`/`web_extract`, `vision_analyze` — dan tulis tabel pemetaannya DI DALAM skill supaya sesi berikutnya
   tidak memanggil nama yang tidak ada. Untuk paket yang mengasumsikan sub-agent: daftarkan profil nyata + skrip
   dispatch, karena tabel routing tanpa profil cuma hiasan.
3. **Buktikan skill benar-benar bisa dipilih**, bukan hanya lolos lint: `hermes skills list | grep <nama>` (harus
   tampil `enabled`) lalu `hermes -s <nama> -z "<pertanyaan pendek>" --yolo` dan lihat jawabannya memakai isi skill.
   Skill bersih-lint tapi tak terpilih = beban mati.

Batas bentuk yang dipakai saat memasang paket begini: deskripsi ≤1024 char DAN menyebut pemicu (ukur dengan
`yaml.safe_load`, jangan dikira-kira dari tampilan), badan <500 baris (blok contoh panjang dipindah ke `references/`,
isi tidak dipotong), path referensi/script harus ada semua.

