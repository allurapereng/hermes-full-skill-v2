## Auto-recovery (wajib untuk run panjang)

Hanya **checkpoint** yang durable; sesi = alokasi GPU, bobot di memori worker.

| exception | arti | tindakan |
|---|---|---|
| `RiverConnectionError` | gagal koneksi, termasuk kapasitas penuh ("Server capacity exceeded") | backoff, rebuild sesi, lanjut dari checkpoint |
| `SessionHeartbeatError` | sesi hilang (subclass RiverConnectionError — urutkan `except` hati-hati) | rebuild sesi |
| `RiverTimeoutError` | timeout; `.request_id` tetap, future masih bisa diambil | pegang `PendingOp` → `.result()` lagi; kalau tidak, resume checkpoint |
| `AuthenticationError`, `ModelNotFoundError` | bug config/auth | **gagal cepat, jangan retry** |
| `RiverError` lain | biasanya bug data | catat + lewati atau perbaiki |

Pola: simpan progres (`next_batch`, path & step checkpoint) dengan tulis-lalu-rename + `fsync`; checkpoint tiap N batch (nama `step_%06d`); saat gagal, rebuild sesi dari `river.Checkpoint(path=..., step=..., checkpoint_type="training")` — string path saja memulihkan bobot tetapi **mengulang step counter dari 0**.

