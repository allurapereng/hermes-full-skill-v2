# j. Sebelum membangun: status, duplikat, level kit

### j. Sebelum membangun: status, duplikat, level kit

Tiga pemeriksaan yang menghemat sesi build yang sia-sia, semuanya dibaca dari server sebelum menulis kode:

1. **`status` kompetisi**: `resolved` = final, **jangan dibangun ulang** (deadline lewat dan juri sudah selesai);
   `open` + `deadline` sudah lewat = jangan dikirim lagi (menunggu hasil). Bangun hanya yang `open` dan deadlinenya
   masih di depan. Audit sekali untuk semua slug di ledger, lalu tulis daftar FINAL/BERJALAN ke satu berkas status —
   tanpa itu, penjadwal lama akan mengirim ulang proyek yang sudah tutup dan membakar kuota.
2. **Duplikat**: dua pipeline yang membangun satu bounty (dua repo, dua PM2) menghasilkan kerja dua kali dan
   membingungkan `final` pick. Satu akun dinilai satu entri, jadi hentikan yang duplikat, lalu pilih repo yang
   gate-nya **lolos** (bukan yang paling baru dibuat). Matikan juga penjaga auto-restart-nya, kalau tidak mesin
   yang sudah dihapus hidup lagi.
3. **Level kit**: `check`/`submit` mencetak `this kit copy is level N and https://make.fun is at level M`.
   Kalau M > N, **unduh ulang kit** (`curl -sSL "https://make.fun/c/<slug>/kit" | tar xz`) sebelum kirim — kit lama
   (tidak membaca/mengirim format yang server baru terima). Level naik beberapa kali dalam sehari (58→60→61→63), jadi
    submit yang tampak "terkirim" bisa berhenti di peringatan level tanpa mengirim apa pun: deteksi sukses dari
    `claim code` atau `checked:`, bukan dari exit code. Pembungkus otomatis (unduh kit → bundle → submit → ulangi bila
    level naik): `scripts/kirim_kit_baru.sh <slug> <repo> "<judul>"`.
    Penyaring gratis-massal (loop `fee show` atas seluruh feed, urut hadiah): `scripts/cek_fee_gratis.sh`.

`--commit` menuntut **sha 40 karakter penuh**; sha pendek ditolak `expected the full 40-character sha`
(ambil `git rev-parse HEAD`, jangan menyalin 7 karakter dari `git log --oneline`).

