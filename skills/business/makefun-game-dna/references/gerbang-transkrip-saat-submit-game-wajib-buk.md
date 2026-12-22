## Gerbang transkrip saat submit game (wajib, bukan opsional)

`thinking_reproduces` menolak entri kalau berkas deliverable ditulis di luar sesi yang dibundel. Aturan kerja:

- `makefun init` dijalankan **di sesi yang sama** sebelum tulisan pertama; repo yang sudah pernah init cukup
  menjalankannya lagi (tidak menulis apa pun, hanya mencetak anchor).
- Sesi penulis harus ber-`cwd` di dalam repo. Sesi yang menulis dari `/root` tidak dihitung — walau kodenya benar.
- `bundle --session-id` butuh `--session /root/.hermes/state.db`; pilih HANYA sesi repo itu.
- `check --transcripts` yang berakhir `not ready: fix thinking_reproduces` berarti server akan menolak; kirim
  hanya kalau operator memerintahkan `--no-bundle-check`, dan beri tahu dia risikonya satu baris.
- Kalau rebuild otomatis gagal (kredit model habis, glb gagal dimuat), **pulihkan versi terverifikasi** dari
  backup dan commit ulang — jangan kirim versi yang lebih buruk hanya karena "baru".

