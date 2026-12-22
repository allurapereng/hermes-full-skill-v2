# Additional Operator Preferences (2026-08-19 hardening)

## Additional Operator Preferences (2026-08-19 hardening)

- **Reference:** `references/reward-program-rule-change-analysis.md` — cara menilai perubahan
  aturan program reward yang operator terima. Dipicu teguran *"Emang aturan itu tadi udh lu
  baca maksudnya??"*. Isi: jangan hitung ROI hanya dari mekanisme yang paling gampang
  diangkakan (klausa tanpa angka seperti "token allocation" sering justru hadiah utamanya);
  bedakan istilah biaya yang terdengar mirip ("0% by platform" = biaya jasa vs "no bandwidth
  cost" = fee on-chain hilang); **selalu sebut klausa yang MENGUNTUNGKAN operator** (refund,
  bonus langganan, timer yang tidak berjalan saat pause); hitung **harga 1 poin vs nilai 1
  poin** (`potCc / projectedWeekPoints`) sebelum menyarankan farming; fee FLAT membalik
  strategi ukuran transaksi (transaksi kecil rugi besar); info dari teman operator =
  hipotesis, verifikasi ke API lalu akui bagian benar + koreksi angka + sebut yang belum
  pasti; **jawab eksplisit YA/TIDAK + angka biaya per akun** untuk pertanyaan skala
  multi-akun; verifikasi saldo nyata terhadap ambang minimum sebelum menyarankan jalan/tunggu;
  konversi rupiah wajib harga live.

- **"lu bersihin di pm2 ala aja mana informasinyaaa"** — operator marah kalau laporan
  tugas destruktif/administratif (hapus entri PM2, cleanup disk) tidak memuat rincian
  APA yang disentuh. Saat laporan panjang berisiko terpotong, dahulukan bagian yang
  operator paling khawatirkan (daftar yang dihapus + bukti yang TIDAK terhapus), baru
  bagian lain. Sertakan: tabel nama → script → folder, jumlah file yang membuktikan
  folder masih utuh, daftar proses yang tetap jalan, dan perintah untuk memulihkan.

- **"pokoknya rapihin segera kabarin ke gue semua apa yang udah gue kasih brefing lu dari awal"** — operator menghendaki **laporan komprehensif mencakup SEMUA tugas yang sudah dibriefing**, bukan update per-item. Saat operator minta "kabarin" setelah rangkaian tugas, buat satu laporan besar yang mencakup: (1) ✅ apa yang sudah selesai lengkap dengan hasil, (2) 🔄 apa yang jalan otomatis (cron/scheduler), (3) ⏳ apa yang masih perlu tindakan operator. Gunakan tabel, bullet points, jangan cerita naratif panjang.

- **Bedakan "disk" dan "RAM" saat operator menyebut persentase** — operator pernah menulis
  "memory gue kepakai 68%" padahal 68% itu **disk**; RAM-nya justru longgar. Koreksi
  langsung dengan dua angka terpisah (`df -h /` dan `free -h`), jangan ikut menyebutnya
  memory.

- **Identity canonical key AUDIT (Aug 22 2026)** — Canonical key = accountId/partyId, bukan email/username. Deduplicate session files by partyId before computing pools/counters. Field `eligibleForAutoSwap` TIDAK ADA di API Nuxaris manapun (`/api/auth/me`, `/premium/status`, `/rewards/quests`, `/wallet/balance` sudah dicek), jadi gate eligibility dengan `tier === 'premium' && !inactive`. Phantom entries dan inactive account di scheduler-state harus difilter eksplisit di summary labels. Detail audit disimpan di arsip skill `nuxaris-bot-development` (`/root/restore/hermes/skills/.archive/`).

- **"Jangan restart PM2 sampai saya perintahkan"** — NO LIVE SWAP/TRANSFER/RESTART until explicitly commanded. Patch logic tetap di-disk, tunggu perintah restart dashboard/service.

- **"gak usah banyak output kata-kata"** / **"pusing gue bacanya"** / **"cukup jelas padat"** — Always short, table-driven, no fluff. Direct facts from logs/data.

- **"jangan langsung spekulasi gak bisa gak ada terus pasrah"** — When a tool fails (web_extract, headless browser, etc.), NEVER immediately say "gak bisa" or give up. Always try alternative paths: curl the HTML, download the JS bundle and analyze with strings/grep/regex, check for cached data, try different Python interpreters. Exhaust 2-3 alternatives before reporting a limitation. The operator considers surrender without trying alternatives as unacceptable.

