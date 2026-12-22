# b. Skor peluang (bukan popularitas)

### b. Skor peluang (bukan popularitas)
- **EV = hadiah ÷ submissionCount**, keduanya dari `GET /api/competitions/<slug>` — bukan dari kesan "bounty besar
  pasti ramai". Selisihnya ekstrem: $1.000 dengan kolam 82 (EV 12,2) vs $250 dengan kolam 7.000 (EV 0,04) = 300×.
  Urutkan SEMUA bounty terbuka menurut EV, baru saring penyaring keras.
- **Saring SETELAH EV, bukan sebelumnya**: (a) harness/agen yang diwajibkan di gate transkrip, (b) `entryFeeUsd > 0`,
  (c) butuh dana/modal sendiri, (d) deadline terlalu dekat, (e) **prasyarat on-chain/akun di luar platform** (mis.
  token/NFT/allowlist yang harus dipegang wallet). Untuk (e): buktikan prasyarat TERBERAT lebih dulu lewat kontrak
  (`balanceOf`, `isRegistered`, dst) SEBELUM membangun deliverable, dan jangan memindahkan dana ke wallet sebelum
  prasyarat pertama terbukti — dua syarat sering berlapis (mis. identitas on-chain + gas), dan memenuhi syarat kedua
  saat syarat pertama nol hanya membakar uang. Prosedur periksa + jalur CLI kontraknya: skill
  `crypto/binance-agent-id-onchain`. Bounty EV tertinggi sering gugur di (a) — mis. "must be
  built in <agen tertentu> on your own account" tanpa akun itu = entri ditolak gate, bukan kalah juri.
- **Jangan menjanjikan persentase kemenangan.** Kolam 8.000 dengan 20 tempat berbayar berarti peluang juara ~1:8.000
  dan peluang masuk tempat ~1:400. Yang boleh dijanjikan: entri dibangun dari RULES yang dibaca penuh, gerbang yang
  menolak kirim bila cacat, dan laporan angka apa adanya setelah skor terbit.
- Cocokkan media yang diminta dengan kemampuan agen (teks/kode/gambar/data)
- **Bila targetnya "hasil sempurna", urutkan kandidat menurut ada-tidaknya bukti objektif, bukan hadiahnya.**
  Peringkat: (1) kit menyertakan contoh dev **beserta jawaban benar** → bisa dibuktikan 100% sebelum kirim, verdict
  deterministik; (2) bounty dinilai mesin dengan rumus poin di RULES → skor bisa dihitung sendiri; (3) bounty ber-juri
  AI → hanya win-rate relatif, tanpa jaminan; (4) bounty yang menilai estetika/kalimat → paling tidak terprediksi.
  Bounty $20 dengan 8 kasus dev berjawaban lebih layak dikejar daripada bounty $100 yang hanya dinilai selera:
  yang pertama bisa gagal-cepat di audit, yang kedua baru ketahuan setelah slot terbakar.
- **Penyaring gratis dijalankan BATCH dari server, bukan dari ingatan.** `makefun fee show <slug>` mencetak `no entry fee` untuk yang gratis, dan `Entry fee of <rantai>: $0.xx USDC` untuk yang berbayar; loop seluruh slug feed lalu grep `no entry fee`. Jangan menyimpulkan gratis dari `entryFeeUsd` feed (sering kosong) dan jangan menyebut "ada N bounty terbuka" tanpa menghitung saat itu — daftar menyusut keras setelah ratusan bounty kita garap (pernah tinggal 17 item, dan hanya 3 yang gratis + belum disentuh).
- **Bila operator minta "N entri gratis", batasnya adalah jumlah bounty terbuka, bukan kemauan kita — dan "entri" ≠ "bounty baru".** Satu bounty menerima beberapa entri (kuota harian 5–20), jadi N gratis dipenuhi dari: (a) bounty gratis yang belum disentuh, (b) entri KEDUA (perbaikan terukur dari kelemahan yang sudah dinamai) di bounty gratis yang sudah masuk. Jangan menutupi kekurangan dengan bounty ber-fee: laporkan pembagiannya apa adanya ("1 terkirim, 1 jalan, 3 siap tapi butuh $1,00") beserta pot + fee masing-masing dan kelas yang mustahil (wajib agen tertentu, butuh akun/kredensial yang tidak ada).
- **Skip** bounty yang deadlinenya < 1 jam (kecuali pipeline sudah siap) atau kalah di rasio ekstrem

