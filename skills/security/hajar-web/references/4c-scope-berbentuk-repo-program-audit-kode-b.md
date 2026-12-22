# 4c. Scope berbentuk REPO (program audit kode, bukan host)

## 4c. Scope berbentuk REPO (program audit kode, bukan host)

Banyak program bounty "web" ternyata scope-nya **repo sumber**, bukan host. Protokol yang dipakai:

1. **Angka program dulu** (gate poin · biaya submit · `kyc_required` · `poc_required` · jumlah laporan valid di halaman program).
   Sampaikan angka itu di laporan pertama: program dengan ratusan laporan terkirim / puluhan valid berarti jalur utamanya sudah
dikerjakan orang lain — arahkan pencarian ke **tepi**, bukan ke jalur utama.
2. **Klon dangkal tiap repo in-scope dan catat COMMIT-nya** (`git clone --depth 1` → `git rev-parse --short HEAD`).
   Laporan ke platform wajib menyebut commit yang diaudit; temuan atas kode yang sudah berubah = duplikat/invalid.
3. **Inventaris dulu, baru baca**: jumlah berkas + baris per repo (`find … -name '*.ts' -o -name '*.rs' | wc -l`,
   `cat $(…) | wc -l`) dan daftar direktori tingkat atas. Satu repo besar (ratusan ribu baris) tidak bisa dibaca habis —
   petakan dulu, pilih modul pemegang aset (kunci, tanda tangan, izin, konstruksi transaksi).
4. **Petakan titik masuk + penjaga yang SUDAH ADA.** Untuk wallet/ekstensi: jembatan pesan halaman↔latar, verifikasi origin,
   whitelist metode, rate limit, penyimpanan kunci, jalur signing. **Tulis daftar penjaga yang sudah ada di ledger** — itu yang
   membuktikan ke mana sisa pekerjaan harus diarahkan (ke tepi: iframe/frameId, origin per-port, izin lintas-origin, jalur WASM).
   Kelas wallet/ekstensi punya checklist khusus (penjaga yang kalau sudah ada = jangan diulang, kelas mati, dan modul
   tempat bug uang masih bersembunyi): `references/wallet-extension-audit.md`.
5. **Delegasi paralel 3 jalur** (VPS ini aman 3–5 anak), satu jalur per modul, kontrak yang sama untuk semua anak:
   read-only · wajib bukti `file:baris` + kutipan · temuan dan hipotesis dipisah · **honest zero boleh dan dihargai** · dilarang mengarang.
   Setelah hasil masuk, tiap kandidat dipotong tiga: **layak dilaporkan? · bisa dinaikkan ke exploit? · apa dampaknya?**
6. Workspace: `targets/<slug>/{scope.md, findings/LEDGER-*.md, evidence/, recon/<repo>}` — `scope.md` memuat gate, biaya, KYC,
   cap bounty, daftar target + commit, dan paragraf OOS apa adanya.
7. **Tiap kandidat hasil mesin wajib lewat gerbang balik tiga langkah sebelum ditulis sebagai temuan** (resep + perintah di
   `references/gerbang-fp-dan-probe.md`):
   (a) *Telusuri prasyarat di jalur yang SAMA* — kandidat "metode X tanpa persetujuan" sering masih lewat
   `ensurePermission`/`requireAuthorizedAccount`/`hasUnlockSession` beberapa baris di bawah header fungsinya. Kutip pemanggilnya.
   (b) *Bandingkan dengan jalur tetangga yang MEMANG memunculkan prompt* (di berkas yang sama). Perbedaan itulah bukti niat;
   kalau semua jalur serupa juga tidak memanggil prompt, itu desain — bukan celah.
   (c) *Tulis plafon dampak apa adanya* ("plafon Low–Medium: tanda tangan tetap syarat") — kandidat tanpa jalur kehilangan dana
   ditulis sebagai consent-boundary, bukan High. Plafon yang dilebihkan = laporan diturunkan/ditolak.
   Ledger mencatat tiap kandidat dengan status **hidup/gugur + alasan teknis satu baris**; jangan hapus kandidat yang gugur.

