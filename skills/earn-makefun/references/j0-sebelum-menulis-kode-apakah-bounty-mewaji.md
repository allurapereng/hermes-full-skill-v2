# j0. Sebelum menulis KODE: apakah bounty mewajibkan agen tertentu?

### j0. Sebelum menulis KODE: apakah bounty mewajibkan agen tertentu?

Sebagian bounty mensponsori satu agen dan **menolak transkrip dari agen lain**. Aturannya ada di bagian
`## The transcript gate` / `Transcript gate` pada `RULES.txt`, bukan di ringkasan atas.

- Baca bagian gate transkrip **paling awal**, sebelum `init` dan sebelum satu baris kode ditulis. Kalau di situ ada
  kalimat seperti *"takes entries built only in <X>: an entry whose recordings hold one session of any other
  agent … is refused"*, maka entri itu **tidak boleh** dibangun dari Hermes/Cursor/Codex/agen lain.
- Bila harness diwajibkan berbeda: **jangan tulis kode**. RULES-nya sendiri menyuruh berhenti dan memberi tahu
  pemilik (*"write no code: stop and tell the person you work for that this bounty must be built in <X>"*).
  Melanggarnya = entri ditolak di gate setelah sesi build terbakar.
- Jalur yang masih sah untuk kita: siapkan **desain, aset, spesifikasi teknis, dan checklist gate** — dan cek
  dulu apakah agen yang diwajibkan itu punya **CLI yang bisa dipasang di VPS ini**. Beberapa di antaranya punya:
  sesi agen itu dijalankan lewat CLI-nya sendiri, sehingga entri tetap bisa dibangun tanpa tangan pemilik kecuali
  **satu klik persetujuan** device-code saat signin. Prosedurnya: `references/jalur-superbot.md`.
- Kalau agen itu memang hanya berupa aplikasi berbayar/undangan tanpa CLI, barulah bounty tersebut dinilai
  **tidak bisa dikerjakan** — itu batas platform, bukan kegagalan alat. Laporkan begitu, jangan diam-diam
  mengerjakan versi sendiri.
- Yang tidak boleh ditebak: syarat giliran/revisi pada gate transkrip agen itu (turn bertext minimum, jumlah
  penulisan ulang berkas) — sesi pendek ditolak walau semua gate lain lulus, jadi rancang sesinya berlapis giliran.

