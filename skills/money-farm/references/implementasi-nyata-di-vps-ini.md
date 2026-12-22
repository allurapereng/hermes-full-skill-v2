## Implementasi nyata di VPS ini
- Registry: `~/.hermes/skills/money-farm/registry/mf.db` · helper `scripts/mf.sh`
  (`init|add|list|score|status|spend|earn|day|report`)
- Mesin berjalan yang sudah ada (platform Tier A saat ini): skill `earn-makefun` (PM2 `makefun-loop`, `mf-antre`),
  skill `earn-taskmarket` (PM2 `tm-loop`), ugig/Hansa (`/root/ladang/*`)
- Pencari cuan otomatis: `/root/ladang/cuan_hunter.py` (PM2 `cuan-hunter`) menelan feed agregat → `CUAN-BARU.jsonl`
  + `/root/taskmarket/PRIORITAS.json`; pemantau task terbuka lintas board: `/root/ladang/ladang_pantau.py` (PM2 `ladang-pantau`)
- Penjaga & pemulih: `jaga_mesin.py` (sehat = log baru sesuai jadwal) · `ulang_gagal.py` (entri gagal-karena-kita
  dikerjakan ulang, maks 8 sesi/hari) · `kirim_terencana.py` (kirim saat jendela rate-limit pulih) ·
  `gerbang_kualitas.py` (tolak submit yang tidak memenuhi brief)
- Kuirk per platform (gate reputasi, payout yang dimatikan platform, label "first-timers", iklan jasa yang
  menyamar sebagai bounty): `references/platform-quirks.md`; gerbang mutu sebelum submit (cek universal, percabangan
  per jenis entri, alat `gerbang_kualitas.py`): `references/gerbang-kualitas-submit.md`
- **Egress per host — jangan asal pakai Tor**: tabel host→jalur yang TERUKUR plus alat pemilih jalur
  (`/root/ladang-dana/keluar.py`: uji langsung → tor-terpatok → tor-acak → SOCKS-US → browser, lalu **ingat
  pemenangnya per host** di `jalur-keluar.json`; `ambil <url> <berkas>` mengunduh lewat jalur yang menang) ada di
  `references/jalur-keluar.md`. Ringkasnya: Tor hanya menolong bila exit-nya TERPATOK dan sudah di-whitelist target;
  kelas Cloudflare (api per-coin/token) tidak ditembus proxy mana pun — pakai browser sungguhan lewat skill
  `blocked-page-recovery` (`scripts/browser_fetch.py`). Tiga vonis yang wajib dibedakan sebelum bilang "terblokir":
  domain mati (NXDOMAIN) · blokir IP/kelas · jalur keluar salah.
- Pantau saldo semua ladang: `/root/ladang/pantau_uang.py` · pelajaran otomatis: `/root/ladang/ilmu_otomatis.py`
- Jalur **gaji remote** (AI training / expert task, bukan bounty): daftar platform + **klasifikasi mana yang tanpa
  wawancara manusia**, isian "years of experience", bio Inggris, bentuk CV (termasuk varian role keamanan),
  aturan halaman job yang terkunci login, dan tanda platform palsu → `references/ai-training-platforms.md`

