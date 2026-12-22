# Panel otak + juri tiruan sebelum submit

## Panel otak + juri tiruan sebelum submit

Satu endpoint OpenAI-compatible biasanya sudah memuat beberapa model kuat (di VPS ini `api.river.ai/v1`: DeepSeek, GLM, Qwen,
Kimi, dan model VL). Alatnya `/root/makefun/ai3.py` (`uji`, `tanya <otak> "<prompt>" --maks N`) dan `/root/makefun/juri.py`
(`nilai <png> --kriteria "..."` / `adu <A> <B>`), memakai model VL untuk menilai screenshot seperti juri. Angka lengkap
korelasi/halusinasi penilai tiruan: `references/makefun-halaman-dinilai.md` §4.

- **Model reasoning butuh `--maks` besar.** Dengan 24–300 token balasannya kosong karena seluruh anggaran habis di
  `reasoning_content`; pakai 2000+ untuk jawaban pendek, 4000–8000 untuk kode.
- **Kriteria juri WAJIB per-bounty.** Kriteria bawaan milik satu genre akan memberi skor 5 pada karya genre lain. Tulis
  kriteria dari brief bounty (apa yang harus terlihat di screenshot) dan simpan sebagai berkas, mis. `kriteria-<kelas>.txt`.
- **Skor juri tiruan tidak monoton** — halaman yang sama bisa diberi 56–85 pada panggilan berbeda, dan ia menilai SATU gambar
  sebagai entri utuh (selalu menuntut "pemenang terlihat" bahkan pada frame tempur). Pakai ia untuk menemukan **cacat nyata**
  (HUD hilang di layar akhir, garis jangkauan tidak tergambar, teks meluber), bukan untuk mengejar angka; keputusan naik/tidak
  diambil dari bug yang tertutup, bukan dari selisih skor 2–3 poin.
- **Juri tiruan tidak boleh jadi penentu kirim.** Terukur: ia memilih versi yang skor servernya 0,29 LEBIH RENDAH (92 vs 84),
  dan memenangkan 14 dari 24 adu melawan dua belas artefak teratas — tetapi versi itu tetap turun di server. Pakai ia untuk
  menemukan cacat dan membandingkan dua kandidat sendiri; keputusan kirim hanya dari skor server. Kalau juri tiruan dan server
  berbeda arah, server yang benar dan hipotesisnya yang salah.
- **Juri tiruan menemukan bug yang lolos dari check**: pada satu entri, seluruh busur jangkauan tidak pernah tergambar karena
  fungsi alpha memakai field yang tidak pernah diset di mode screenshot (NaN → alpha 0), dan layar akhir tidak memanggil HUD.
  Keduanya tidak terlihat di gate berkas; hanya terlihat saat gambar dinilai.

