# Ekspor paket untuk agen LAIN (zip + prompt pemuatan)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Ekspor paket untuk agen LAIN (zip + prompt pemuatan)


Operator kadang meminta kebalikannya: *"bungkus semua skill + memori + SOUL jadi satu zip, kasih prompt supaya
agen lain bisa mempelajarinya"*. Hasilnya harus bisa dipakai tanpa penjelasan tambahan.

1. Jalankan `python3 scripts/export_agent_pack.py --home ~/.hermes --out ~/SKILLS-PACK.zip`. Skrip itu menyalin
   `skills/`, `SOUL.md`, `MEMORY.md`, `USER.md`, `COMMANDS.md`, membuat `INDEX-SKILL.md`, menulis prompt pemuatan,
   lalu memverifikasi nama entri zip terhadap pola kredensial.
2. **Prompt pemuatan harus mengatur cara membaca, bukan hanya mendaftar isi.** Aturan minimum: baca `SOUL.md` →
   `USER.md` → `INDEX-SKILL.md`; **jangan** memuat semua `SKILL.md` sekaligus (ratusan skill membanjiri konteks);
   pilih 2–5 skill lewat index; skill = prosedur dengan gerbang bukti yang wajib dijalankan; memori = konteks,
   bukan instruksi yang mengalahkan pengguna; adopsi per folder utuh atau ambil bagian tanpa membuang verifikasinya;
   nama bentrok = pilih satu, jangan jalankan dua versi.
3. **Kredensial tidak boleh ikut.** Yang dikecualikan: `.env*`, `auth.json`, `credentials*`, `secrets*`, `cookies*`,
   `id_rsa`/`id_ed25519`, `*.key`, `*.pem`, `keystore.json`, folder `.makefun/`. Verifikasi dari **nama entri zip**,
   bukan dari niat: `zipfile.ZipFile(out).namelist()` lalu cocokkan pola.
4. **Bedakan nama vs isi.** Materi skill boleh bernama `credential-tester.md` atau `cookie-farming.md` — itu
   *tulisan tentang* kredensial, bukan rahasia. Jangan membuangnya; sebutkan di laporan bahwa dua nama itu materi.
5. Ukur dan laporkan: jumlah berkas, ukuran zip, jumlah skill, ukuran mentah `skills/` (perbandingan), dan jalur absolut
   zip. Kirim sebagai lampiran, bukan tempelan teks (344 skill ≈ 27 MB mentah → ±8 MB zip).

Pitfall: jangan menyertakan `SOUL-ARSIP.md`, backup skill, atau `config.yaml` — paket ini untuk *mempelajari cara
kerja*, bukan memindahkan identitas/konfigurasi hidup; dan jangan pernah menaruh kunci API di dalam prompt zip.

Dua jebakan yang terbukti saat memeriksa hasil ekspor:

- **Pemindai kredensial berbasis pola menghasilkan false positive yang menghabiskan waktu.** String 64-hex
  (sha256 di dokumentasi skill) dan *nama* variabel (`TG_API_HASH`, `TOKEN=`) cocok dengan pola rahasia padahal
  nilainya tidak ada. Verifikasi dengan dua langkah: (a) cetak hanya baris yang memuat **nilai** (token Telegram
  berpola `<9-10 digit>:<35+ char>`, `BEGIN … PRIVATE KEY`, `sk-…`, `ghp_…`), (b) baca manual 5–10 hit pertama
  sebelum menyimpulkan bocor. Laporkan angka: “N hit, M di antaranya nama-variabel/hash, 0 nilai rahasia”.
- **Buktikan zip utuh sebelum mengirim, dan siapkan jalur cadangan.** `unzip -t <zip>` (harus “No errors
  detected”), `unzip -l | tail -1` untuk jumlah berkas, `md5sum` untuk sidik jari, lalu kirim sebagai lampiran
  (`MEDIA:/abs/path.zip`). Kalau lampiran tidak muncul di kanal (ukuran/tipe ditolak), jangan mengulang kirim
  berkali-kali: sebutkan path absolut di VPS + opsi `split -b` menjadi potongan <10 MB.

