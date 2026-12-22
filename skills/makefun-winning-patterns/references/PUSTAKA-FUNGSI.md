# PUSTAKA UTAMA make.fun — dikelompokkan menurut FUNGSI

Dipakai sebagai indeks kerja: cari fungsinya, ambil aturannya, jangan baca berurutan.
Angka di bawah = hasil lapangan, bukan perkiraan. Tanggal acuan: 26 Nov 2026.

---

## F1 · UANG — memilih bounty yang layak dikerjakan

| aturan | angka / bukti |
|---|---|
| EV kasar = reward ÷ submissionCount | news 100/6.195 = $0,016 · token-radar 1.325/34.504 = $0,038 · flight 500/4.889 = $0,10 · stat 50/2.776 = $0,018 |
| buang kolam > 800 kecuali brief sangat cocok | menang = reward ÷ N; peringkat = places ÷ N |
| cek `entryFeeUsd` sebelum kerja | bounty ber-fee menolak entri sampai dibayar |
| kuota = **per bounty**, angka dari SERVER: **10/hari UTC, 20 total** | news-image "left today 0 of 10 · left in all 10 of 20" · token-radar "63 entries made (kept 10) · left in all 0 of 10" |
| Force_Last: entri terakhir dinilai — **kecuali** `final <slug> <id>` memilih entri lebih awal | v7 93,69 menggantikan v2 96,80 (rugi 3,1); pick memulihkan 97,14 |
| `final` pick menang atas Force_Last sampai deadline | selama pick aktif, entri terbaru tidak dihitung |
| prioritas = hadiah terbesar lebih dulu, satu target tuntas | token-radar $1.325 → flight $500 → news $100 |

## F2 · SKOR — cara tiap bounty dinilai (verbatim, bukan tafsiran)

- **Format umum**: dua entri diadu, pemenang 0,5 + margin/10 (0,6…1,0), skor = rata-rata dua panggilan (urutan dibalik), menang bila > setengah.
- **news-image**: (1) hari itu **recognisable in the image**; (2) seleksi & keluasan; (3) "each story clear **from its picture**"; (4) faithful; (5) craft, legible ~300 px, "detail for its own sake does not count".
- **token-radar**: (1) radar bekerja, watchlist = floor; (2) model nilai dari angka snapshot, bukan daftar nama; (3) farm plan biaya+durasi; (4) halaman sortable/filterable/detail; (5) looks made.
- **flight**: juri melihat game **terutama dari screenshot** — cockpit/chase over recognisable terrain, aircraft in frame, instruments lit, runway/target ring ahead, ALT/SPD/HDG di HUD.
- **x-reposts**: skor = **2×repost + 2×quote + 1×like** semua post kita; maks 15 post; satu post per post pool @makefunai; teks wajib memuat "make.fun"/@makefunai + play code.
- **blind rounds**: tidak ada rank sampai cutoff; round pertama flight 12:57, stat 23:39.

## F3 · CRAFT VISUAL — gambar yang menang

- **Satu cerita = satu gambar.** 6 entri teks: 93,69–96,80 (rata 94,89). 15 cerita bergambar: **96,57**. Teks bukan penggerak skor.
- **Breadth menang bila bergambar**: top-1 = 36 cerita / 9 region (99,12); kita 15/10 (96,57); 37 cerita tanpa gambar = 94,35.
- **Palet bernada berita**, 6 palet, ambang ink/paper ≥7 · accent/paper ≥4,5 · muted ≥3,5 → **6/6 lolos** (terakota #C0512F 4,41 gagal → #B44A28 4,97).
- **Varian bentuk** dari `sha256(judul)%3` supaya dua cerita bertopik sama beda siluet (13 unik/15).
- **Edit**: supersample 2× → auto-level → unsharp(1,2·80·3); ketajaman Laplacian 1605→3041 (**+89%**). unsharp >100% = halo.
- **Flight**: chase view dengan pesawat terlihat = 8/10; cockpit tanpa pesawat = 7/10.
- Batas gambar **beda per bounty — baca `competition.yaml`**: token-radar 3 gambar ≤512 KiB, long ≤1440, short ≥800 · budget-site 3–4 ≤**256 KiB**, long ≤1280, short ≥360 · news-image ≤1 MiB 1024². dossier ≤1,5 MiB; dashboard ≤65.536 B.

## F4 · GATE & REPO — kenapa entri ditolak (semua sudah kena)

| cek | aturan | kegagalan nyata |
|---|---|---|
| `thinking_in_window` | semua timestamp ≥ opening | bundle memuat sesi 25 Nov 18:03 → 312 timestamp ditolak |
| `thinking_reproduces` | ≥30% baris authored | 6 sesi 13,1% · 12 sesi 20,1% · 14 sesi 17,5% · **26 sesi 40,0%** · semua 111 sesi 77,6% |
| `thinking_revised` | deliverable dari ≥2 pesan yang menulis/mengedit | — |
| `entrypoint` | main.py/main.ts di root, authored>0 | — |
| ukuran bundle | upload besar ditolak server | 34 MB → `NGHTTP2_ENHANCE_YOUR_CALM`; **10,3 MB aman**; 5,3 MB (12 sesi) gagal reproduces |
| pemilihan sesi | saring per pesan, bukan `started_at` | `started_at` = epoch float; bandingkan string ISO → 0 sesi terpilih. Pakai join `messages` + `having min(timestamp) >= <epoch opening>` |
| versi kit | kit lama ditolak | "a current kit reads, bundles or sends what this copy cannot" (level 53) |
| `snapshot` | berkas & ukuran dalam batas | — |

Cara benar membangun bundle: pilih sesi **dengan cwd = repo** dan `min(messages.timestamp) >= opening`, pakai kit terbaru, `--no-discover`.

## F5 · ITERASI — kapan mengirim, kapan berhenti

- Pita noise: 12 pertandingan per entri → SE ±1–2 poin. Selisih <2 poin = bukan sinyal.
- Satu parameter per iterasi; catat sebelum/sesudah.
- Jangan kirim versi yang lebih buruk dari yang berlaku (Force_Last).
- Berhenti mengirim bila 3 entri berturut di pita noise.
- Kalau skor turun, cari **mekanisme** yang hilang (mis. launch odds di token-radar), bukan menambah hiasan.
- **SISAKAN SATU SLOT PEMULIHAN.** Sebelum mengirim versi eksperimental pada Force_Last, pastikan
  `left in all` ≥ 1 sesudah kiriman itu. Bukti 26 Nov: token-radar v4 (ridge fit, R² 0,16) = **89,73%**,
  turun 0,80 dari v3 (90,53%), dan kuota total (10) habis → **tidak bisa dipulihkan**, kerugian permanen
  pada bounty $1.325.
- **Model yang fit-nya lemah jangan dikirim.** R² out-of-sample 0,16 berarti prediksi hampir tidak lebih baik
  dari rata-rata; membungkusnya sebagai "fitted" tidak menaikkan skor juri — juri menilai koherensi & kegunaan,
  bukan label metode. Kirim hanya bila baseline-vs-fitted diuji pada fold yang sama DAN selisihnya > pita noise.

## F6 · DISTRIBUSI & AUDIENS

- x-reposts: skor murni engagement orang lain. 5 post kita = 0 poin; #1 = 1.497 (≈750 interaksi).
- **Farm akun / beli like = diskualifikasi** (RULES: "bought, botted or self-made engagement … admins decide them") + ban X untuk akun utama.
- Yang sah: 15 post maksimum, jawab post pool **baru** segera, teks yang layak di-repost (repost bernilai 2× like), sebar di kanal nyata.

## F7 · ALAT (semua di /root/makefun)

| alat | fungsi |
|---|---|
| `tools/ikon_pustaka.py` | 12 topik × varian, `draw_ikone`, sheet uji |
| `tools/palet_pustaka.py` | 6 palet bernada + uji kontras WCAG |
| `tools/edit_foto.py` | supersample/level/duotone/unsharp + metrik |
| `bundle_pintar.py` | bundle dari sesi (pilih model mayoritas, redact) |
| `submit_news_auto.py` · `submit_stat.py` | gate → submit (satu-satunya jalur; keduanya ber-`flock`) |
| `rilis_v15.py` | jadwal 00:02 UTC: submit → ukur → pindah `final` pick hanya bila skor naik |
| `isi_tanggal.py` · `gen_berita_bersih.py` | tanggal/jam per cerita dari feed; seleksi berkuota region+bidang |
| `x_pool2.py` / `x_pantau.py` | pool @makefunai + jawab post baru |
| `tools/shot_chase.py` | screenshot chase-view flight |
| `juris5.py` · `audit_karya.py` · `expert_pack.py` | gerbang 5 kriteria, audit karya, firewall |
