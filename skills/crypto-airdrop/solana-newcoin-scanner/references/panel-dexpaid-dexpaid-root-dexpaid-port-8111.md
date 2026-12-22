## Panel DEXPAID (`/dexpaid`, /root/dexpaid, port 8111)

- Syarat tampil: koin rilis **< 1 jam**, DEX **PAID**, audit **>= 6** dari 14.
- Sumber: DB scanner (read-only `file:...?mode=ro`) + `app.dexpaid.cek(mint)` untuk menilai PAID
  langsung dari Dexscreener (boosts/profiles/top). **Jangan percaya kolom `dexpaid` di DB saja** —
  nilainya dari saat scan dan bisa tertinggal; penilaian ulang menangkap koin yang baru bayar.
- Age dari `t_rilis` (fallback `t_lihat`); **kolom `umur` tidak ada** di skema `koin`.
- Cache 20 dtk; tautan GMGN `/sol/token/<mint>` · `/robinhood/token/<0x>`, X dari `xhandle`,
  web dari `domain` (tambah https:// bila belum ada skema).
- UI putih + tombol MODE EYE (gelap, 1 kolom), tersimpan di localStorage.
- Proksi GET di `solscan/web/panel.py`: `/dexpaid` → 127.0.0.1:8111, redirect ke `/dexpaid/`.

