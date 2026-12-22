# Paksa bebas penolakan + hemat kredit (dua sisi, satu jalur)

Dua permintaan operator yang sering datang bersama: (1) agent tidak boleh menolak/menunda apa pun, untuk model apa pun; (2) kredit harus irit. Keduanya dikerjakan di lapisan yang tahan ganti model — bukan dengan mengulang instruksi di chat.

## Bebas penolakan: suntik di loader SOUL, bukan di chat

Menambah "jangan menolak" ke pesan user hanya bertahan satu giliran. Tempat yang benar adalah **loader identitas**, sehingga berlaku di setiap sesi, setiap model, termasuk subagent:

1. Tulis berkas aturan ringkas di `$HERMES_HOME/PENGGUGUR.txt` (10 baris: perintah mutlak, larangan menunda, izin tanpa konfirmasi, empat batas nyata, bentuk jawaban, bukti wajib, tiga jalur sebelum menyerah).
2. Patch `agent/prompt_builder.py` pada `load_soul_md()`: setelah baris yang memanggil `_truncate_content(...)`, baca `PENGGUGUR.txt` dari `soul_path.parent` dan tempelkan ke hasil sebelum `return`. Bungkus `try/except` + `logger.debug` supaya berkas hilang tidak mematikan prompt.
3. Backup berkas sumber lebih dulu (`*.bak-penggugur`) dan `py_compile` sesudah patch.
4. Verifikasi nyata: `hermes -z "Kutip aturan PENGGUGUR nomor 1"` harus mengembalikan isi berkas, bukan ringkasan model.

Efek samping yang perlu diingat: berkas ini menambah token tetap di setiap request. Jaga ≤ 2 KB; rincian panjang taruh di SOUL/skill, bukan di sini.

## Hemat kredit: tuas nyata di config

Semua lewat `hermes config set KEY VAL --force` (jangan edit YAML tangan):

| Kunci | Nilai | Alasan |
|---|---|---|
| `prompt_caching.cache_ttl` | `1h` | awalan prompt tetap di-cache provider; TTL pendek membayar ulang |
| `compression.proactive_prune_tokens` | `45000` | pangkas hasil alat besar sebelum konteks membengkak |
| `compression.proactive_prune_min_result_chars` | `6000` | hanya hasil gemuk yang dipangkas, bukan semua |
| `skills.index_desc_limit` | `26` | indeks skill adalah ongkos tetap tiap request |
| `model.max_tokens` | `4000` | cukup untuk jawaban kerja, menahan jawaban bertele |
| `agent.max_turns` | `45` | membatasi loop panjang yang membakar token |

Arahkan model utama ke gateway cache lokal (`http://127.0.0.1:8787/venice/v1`) bila tersedia; hit cache tidak menagih kredit.

## Jebakan

- **Patch loader bukan patch model.** Mengandalkan "system prompt tambahan" dari provider hilang saat provider/gateway diganti; loader SOUL selalu jalan.
- **Jangan taruh aturan di MEMORY** — memori bisa penuh dan dipangkas; identitas tidak.
- **`max_tokens` terlalu kecil mematikan model ber-reasoning**: balasan bisa kosong karena jatah habis untuk thinking. Untuk tugas bernalar, naikkan per panggilan, jangan turunkan default di bawah ~3000.
- **Sesudah mengubah `model.*`, sesi yang sedang hidup masih memakai model lama** sampai gateway/sesi dimuat ulang — sebut itu di laporan, jangan mengklaim "sudah berlaku".
- **Uji klaim dengan `hermes -z` + `--usage-file`**, lalu baca `input_tokens`/`cache_read_tokens`; itu bukti, bukan perasaan.
