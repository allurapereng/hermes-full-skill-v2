## Benchmark dulu, kirim kemudian

- **Artefak peserta bounty yang masih berjalan hampir selalu belum terbit.** `/api/competitions/<slug>/results`
  membalas `{success,error}` kosong, daftar `submissions` memberi `score.value = null` dan status
  `preparing/running`, dan `/api/submissions/<id>/artifact.webp` tidak berisi gambar sampai fase final. Jangan
  memaginasi ribuan submission untuk "melihat musuh" — hasilnya nol dan waktunya habis.
- **Pembanding yang selalu tersedia**: juara bounty game yang sudah resolved di `/brain/hermes/juara/artefak/`
  (`threejs-fps-02`, `roblox-game-01`, `roblox-brainrot-01`, `tiny-chess-01`). Buka satu-dua dengan vision,
  catat apa yang membuatnya terbaca "game jadi", lalu sebut status artefak lawan ke operator apa adanya
  (belum terbit) — jangan mengarang pembanding.
- **Entri pertama yang sekadar "sudah jalan" bukan kandidat kirim.** Kalau frame belum memuat HUD padat,
  radar/peta, feed kejadian, dan keadaan akhir, bangun ulang dulu; operator menolak karya yang terasa kuno
  walau secara teknis lolos gate.

