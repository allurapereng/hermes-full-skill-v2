## 5. Program/v1 (radar dsb.): lima kriteria juri, berurutan

1. Radar bekerja: board mencakup seluruh watchlist, rank by implied value yang dinyatakan, screenshot & kode sepakat.
2. Model nilai diturunkan dari angka snapshot (TVL, growth 7d, umur tanpa token) — bukan daftar nama hardcoded; board memisahkan yang sudah punya token.
3. Farm plan: langkah konkret + biaya + waktu.
4. Halaman: sortable, filterable, detail per baris, terbaca sekali lihat.
5. Kesan dibuat: palet dipilih, spasi konsisten, tipografi terbaca — ukur dengan
   `references/dashboard-visual-rubric.md`: header ≤150 px, **≥5 baris tabel utuh di layar pertama** pada 1440×1400,
   sel 13 px, angka tabular rata kanan, 7D berwarna fungsional (#0a7847 / #b02a20), bar 6 px, kontras label ≥4,5:1.

**Batas gambar beda per bounty — baca `competition.yaml` sebelum render.** Dua kelas yang sudah kita kena:
program/v1 (radar) 3–4 screenshot **≤512 KiB**, long side ≤1440, short ≥800; site bounty 3–4 screenshot
**≤256 KiB**, long side ≤1280, short ≥360. Renderer yang sama bisa menghasilkan keduanya, tetapi parameter q/lebar
harus disetel per bounty — salah baca batas = entri valid ditolak di baris `screenshots`.

Gate yang membunuh diam-diam: `thinking_reproduces` (≥30% baris deliverable harus ada di transkrip, DAN
entrypoint wajib punya baris authored). Yang menipu: repo bisa **98,3% tulisan agen lalu tetap ditolak** karena
`main.ts` disalin dari `starter/` byte-for-byte — server menulis *"the entrypoint main.ts is not counted (kit) …
byte for byte, so your agent wrote no line of it"*. Baris starter kit tidak dihitung sebagai tulisan agen, jadi
**entrypoint harus ditulis ulang sendiri, bukan disalin**: beri ia tugas nyata (periksa cap ukuran screenshot &
jumlah berkas, pindai rujukan jaringan terlarang, cetak ringkasan isi output) supaya tulisannya punya alasan,
bukan sekadar rename. Ukur sebelum submit: `makefun check --kit <kit> --repo <repo> --transcripts <bundle>`,
lalu cari baris `thinking_reproduces` — ia harus menyebut entrypoint punya N baris authored, bukan hanya
persentase total. `--no-bundle-check` TIDAK melewati gate ini di server; ia hanya melewati pemeriksaan lokal.

**`--commit` wajib sha 40 karakter penuh.** `--commit 63c7bd1` ditolak `expected the full 40-character sha`
sebelum apa pun dikirim. Ambil `git -C <repo> rev-parse HEAD` dan pakai hasilnya utuh — jangan mengetik
singkatan dari `git log --oneline`.

**Screenshot dan build adalah dua langkah, bukan satu.** Skrip render menulis ke `screenshots/` di root repo
(game/radar) atau `gen/entry.png` (news); `out/screenshots/` dan `out/dossier.json` hanya salinan yang dibuat
build (`main.ts`/`main.py`). Urutan benar: render → build ulang → commit; kalau build dilewati, dossier & contact

> lanjut: `references/5-program-v1-radar-dsb-lima-kriteria-jur-2-2.md`
