# Alasan tolak (wajib dicatat, bukan dibuang diam-diam)

| gejala | arti | tindakan |
|---|---|---|
| body diawali `<!DOCTYPE`/`<html>` | halaman UI, bukan spec | catat TOLAK-HTML, cari `servers[]` di JS |
| `content-type: text/plain` dengan isi JSON | converter salah label | uji `jq` dulu; bila gagal → TOLAK |
| 401/403 | spec di balik auth | catat, ulangi tanpa header bila memungkinkan |
| 404 tapi di arsip ada | spec dipindah | ambil dari wayback, catat LINK-STALE |
| `jq` keluar non-0 | JSON rusak/terpotong | TOLAK; coba `Range` sekali |
| `paths` ≤3 | boilerplate/contoh | tandai LEMAH, jangan diaudit lebih dulu |
| `servers[0].url` ≠ domain asal | contoh repo | TOLAK-CONTOH |
