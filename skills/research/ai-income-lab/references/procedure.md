# Procedure

## Procedure

### Step 0 — Intake (blocking)

Baca `references/intake.md`. Kumpulkan: level skill, modal awal, jam/minggu, selera kerja berhadapan pelanggan, deal-breaker, negara + jalur pembayaran. Tulis profil ke `<runs_dir>/<tanggal>-<slug>/profile.md` memakai `templates/profile.yaml`.

Tanpa profil, tidak ada riset. Kalau operator tidak memberi apa pun, usulkan profil default dalam satu paragraf dan minta persetujuan satu kata.

### Step 1 — Sempitkan

Kalau permintaannya lebih luas dari yang bisa dicakup tiga beat secara berguna ("bagaimana caranya dapat uang dengan AI"), potong jadi dua-tiga sudut, sebut alasannya, dan mulai dari situ alih-alih mandek.

### Step 2 — Urai

Pilih 3-6 beat dari `references/beats.md`. Satu sudut per beat. Sesuaikan beat dengan level dan modal operator — jangan kirim beat teknis ke pemula tanpa modal build.

### Step 3 — Kirim paralel

Semua pengiriman keluar di giliran yang sama, jangan satu per satu. Setiap kiriman membawa:

- profil operator lengkap, **ditempel**, bukan dirujuk
- satu prompt beat dari `references/beats.md`
- pertanyaan eksplisit dengan bentuk jawaban yang terbatas
- kontrak keluaran: kandidat berangka, sumber bertanggal, dan upaya penentuan tier bukti

Kirim ulang lebih sempit daripada menerima hasil pertama yang tipis.

### Step 4 — Uji tekanan

- Setiap kandidat berangka → pass verifier (`references/evidence-rubric.md`, penentuan tier).
- Setiap kandidat dengan tumpukan tool, langganan, atau unit economics → pass biaya & margin.
- Tier dari verifier mengalahkan optimisme kamu. Tier C, D, atau margin negatif berarti potong atau tandai belum terverifikasi. Tidak pernah berarti "menjanjikan".

### Step 5 — Potong

Catat setiap pembunuhan dengan alasannya di `<runs_dir>/<tanggal>-<slug>/cut-list.md` memakai `templates/run-report.md`. Daftar potong adalah deliverable, bukan lampiran.

### Step 6 — Brief yang lolos

Hanya tier A dan B, dan hanya setelah pass biaya. Isi `templates/brief.md` lengkap — semua field, termasuk kalimat penutup kenapa play itu gagal untuk **operator ini**. Field tidak lengkap berarti brief belum siap.

### Step 7 — Lapor

Mulai dari yang lolos. Lalu daftar potong beserta alasan. Lalu satu baris tentang apa yang kamu menolak untuk diriset dan kenapa. Kalau tiga play lolos, kirim tiga dan katakan begitu.

