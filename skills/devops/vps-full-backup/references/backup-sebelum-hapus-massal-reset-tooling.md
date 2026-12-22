# Backup sebelum hapus massal ("reset tooling")

## Backup sebelum hapus massal ("reset tooling")

Reset besar (buang workspace audit/bounty, sekolah, mesin scan) selalu **backup dulu**, tapi
`tar czf` seluruh workspace adalah cara yang salah: di dalamnya ada klon repo (belasan GB per klon)
sehingga tar menembus batas waktu tool dan meninggalkan **file parsial raksasa yang tampak seperti
backup**. Aturan:

1. **Seleksi berdasarkan nilai, bukan ukuran folder.** Wajib: `forms/`, `queue/`, `creds/`,
   `tools/*.py`, dokumen aturan/protokol, `targets/*/findings/` + `targets/*/scope.md`.
   Tidak: klon repo di `recon/`, `node_modules`, `.git`, `target/` Rust, cache.
2. **Satu arsip per topik**, lalu periksa tiap arsip (`du -h` + `tar tzf | wc -l`). Hasil seleksi
   yang benar biasanya puluhan MB, bukan GB.
3. **Yang memang besar ditaruh di latar** (`background=true` + penanda selesai di `/tmp`), dan
   folder itu **baru dihapus setelah penanda muncul** — jangan menghapus sambil menunggu tar.
4. **Arsip parsial dari tar yang timeout adalah sampah: hapus.** Keberadaan file `.tgz` bukan bukti
   backup sampai `tar tzf` berhasil membacanya.
5. Setelah penghapusan, **verifikasi daftar pengecualian operator satu per satu** (folder ada +
   `du -sh`), dan sebutkan item ambigu yang sengaja **ditahan** sebagai keputusan operator —
   jangan menghapusnya diam-diam dan jangan mengklaim selesai sebelum daftar itu dicek.
6. **Restore selektif, bukan seluruh workspace.** Perintah kerja berikutnya biasanya tetap butuh
   alatnya: ekstrak HANYA arsip kecil (`tar xzf <arsip-penting> -C /root/<workspace>`) — skrip di
   dalamnya memakai path relatif, jadi langsung jalan tanpa ditambal. Jangan mengekstrak arsip
   repo/klon "sekalian": itu mengembalikan puluhan GB yang baru saja dibuang dan waktu habis untuk
   sync, bukan untuk kerja. Sebutkan apa yang dipulihkan + ukurannya di laporan, dan tegaskan
   bahwa pemulihan alat tidak membatalkan reset (data target besar tetap dihapus).

