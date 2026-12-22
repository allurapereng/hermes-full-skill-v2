## Armada otomatis: status PM2 bukan bukti kerja (wajib dipatuhi)

Kalau operator minta "jalan otomatis tanpa perintah, laporkan setiap temuan", armada = beberapa proses kecil
(penembak antrean · pemutar sapuan · penjaga restart · **pelapor berkala** · pemantau pembayaran), bukan satu
daemon besar. Empat gerbang yang tidak boleh dilewat:

1. **`online` ≠ bekerja** — bukti kerja adalah baris log bertimestamp baru / mtime berkas hasil, bukan kolom status PM2.
2. **`pm2 restart` tidak memuat ulang modul Python** — setelah menambal, verifikasi baris start baru atau `kill <PID>`.
3. **Ambang gas/nilai wajib di bawah saldo nyata DAN cabang berhenti wajib mencetak alasan** — mesin yang keluar diam
   dilaporkan sebagai "mati" padahal bug ambang.
4. **Saldo: baseline = MIN dua bacaan, delta = MIN dua bacaan sesudah jeda** — sekali baca = delta palsu (positif/negatif).

Armada tanpa pelapor = armada yang dianggap mati oleh operator. Pelapor berkala menulis status tiap mesin, saldo,
jumlah transaksi per kelas, ukuran antrean, dan VERDICT apa adanya (`belum ada dana masuk` juga hasil yang sah).
Rincian bentuk armada + jebakan operasional: `references/mesin-ladang-otomatis.md`.

