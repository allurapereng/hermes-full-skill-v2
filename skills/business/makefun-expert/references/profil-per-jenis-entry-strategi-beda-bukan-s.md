## Profil per jenis entry (strategi beda, bukan satu resep)

| jenis | persona | alat wajib | gerbang tambahan |
|---|---|---|---|
| growth | MUSE/HERALD | hermes-artifex · meta_brief · expert_pack | rubrik visual ≥40/50 atau metrik sosial tervalidasi |
| code | ATLAS/SCRIBE | demiurge · expert_pack · self-repair | situs offline 1 berkas + ukur byte + audit aksesibilitas |
| trading | ATLAS | meta_brief · self-repair | invariant angka + uji out-of-sample |
| games | ATLAS | meta_brief | hanya bila kolam <400 |
| forecasting | SCRIBE | meta_brief | kalibrasi probabilitas |

### Gate khusus kelas game (browser, file statis)

- **Screenshot**: 3–4 berkas, tiap ≤256 KiB, sisi panjang ≤**1280**, sisi pendek ≥480. Renderer bawaan sering
  menghasilkan 1600×1000 → resize (LANCZOS) sebelum `main.ts`, kalau tidak gate menolak walau gambarnya bagus.
- **`check` membaca snapshot commit HEAD**, bukan working tree: berkas yang belum di-commit dilaporkan
  "snapshot has no main.ts" padahal ada di disk. Commit dulu, baru check.
- **Entrypoint di root wajib ada dan authored** — aturan "jangan membaca sebelum menulis" berlaku sama.
- **Blind round**: skor/rank tidak tampil sampai putaran selesai dan hanya entri terakhir per akun dinilai.
  Kirim perbaikan **sebelum cutoff** putaran yang dituju; jangan kirim versi yang belum lolos gate hanya karena
  "masih ada waktu".

