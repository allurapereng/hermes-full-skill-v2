# Notifikasi grup Telegram (`notify.py`)

## Notifikasi grup Telegram (`notify.py`)
Operator menilai koin dari notif, jadi notif harus memuat **daftar gerbang LENGKAP**, bukan hanya yang gagal.
- **Blok gerbang**: satu blok `<pre>` monospace, kepala `GERBANG n/total`, lalu satu baris per gerbang: `✓/✗` + nama
  dipadankan (potong `[:14]`) + `ket` apa adanya. `ket` WAJIB `html.escape()` (memuat `>`, `&`, `<`). Contoh baris:
  `✗ Momentum     +0.3% — pita sehat 2%…60%`. Lolos-gagal yang tidak terukur ditulis *tidak terukur*, **jangan** dibiarkan
  tampak lolos — "lolos karena buta" adalah laporan palsu ke operator.
- **Batas 4096 char Telegram**: jangan kirim satu pesan besar. Aturan batch yang terbukti: kandidat **baru 2 koin/pesan**,
  kandidat **lolos 1 koin/pesan** (+ blok DEEP SCAN), **perubahan status 3 koin/pesan**. Tambahkan pengaman: kalau `len(teks) > 3900`,
  susun ulang tanpa blok gerbang penuh lalu kirim — lebih baik kehilangan detail daripada gagal kirim senyap.
- **Kelas visual**: SEHAT 🟢 / LUMAYAN 🟠 / STANDAR 🟡 / BAHAYA 🔴 dihitung dari deep scan on-chain (mint/freeze authority,
  konsentrasi top1 ≥60% / top10 ≥95%) + gerbang gagal + bentuk grafik & jarak dari puncak. Tulis kelas + nilai 0–100 di baris pertama.
- **State notif menyimpan `terkirim`, bukan `dikenal`**, dan ditandai HANYA bila pengiriman `ok=true`. Menandai saat koin
  "terlihat" membuat kandidat yang muncul >N sekaligus hilang senyap (tidak pernah terkirim, tidak pernah diulang).
- Notif hanya untuk hal yang berubah (kandidat baru / kelas berubah / jumlah gerbang lulus berubah); ringkasan periodik 15 menit
  — di luar itu diam. Operator membenci pengulangan.

