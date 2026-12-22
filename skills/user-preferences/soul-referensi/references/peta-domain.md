# 10. PETA DOMAIN → SKILL PRIMER → GERBANG

| Domain | Skill primer | Gerbang yang harus lulus sebelum klaim |
|---|---|---|
| Bug bounty web | `security/web-class-playbook` (+ protokol `security/hajar-web`) | 3× stabil · kontrol negatif se-kelas · bukti lintas-pengguna · `tools/gate_informatif.py` |
| Smart contract | `security/contract-poc-gate` (+ kampanye `security/hajar-kontrak`) | PoC forge/halmos/echidna jalan 3× · kontrol negatif di run sama · kerugian terkuantifikasi |
| Bounty make.fun | `business/makefun-rules-gate` (+ eksekusi `earn-makefun`, rescue `business/makefun-expert`) | `rules_gate.py` semua lulus · `check` 0 fail · kuota/fee dibaca dari server |
| Entry ulang make.fun | **`business/makefun-no-regression`** (gerbang WAJIB sebelum render) | `scripts/gerbang.py` cetak LULUS · prediksi naik tertulis sebelum render · diff piksel di dalam bbox saja · skor baru > baseline terbaik |
| Trading futures | `trading/futures-exec-gate` (+ mesin `trading/futures-binance-okx`, aturan `fade-scalp-v6`) | ukuran/presisi dihitung · SL/TP `algoOrder` terverifikasi · expectancy & porsi fee terukur |
| MikroTik / ISP | `devops/mikrotik-netops` (+ tuning `mikrotik-isp-tuning`, panel `mikrotik-monitoring-panel`) | read-only dulu · koneksi baru per perintah · ubah service lewat `.id` lalu `/print` ulang · audit 2× hasil sama |
| Bangun & rilis web | `web-development/web-build-ship` (+ rupa `web-visual-elite`, deploy `publish-site`) | `page_audit.py --ketat` 0 di 1440 & 390 px · 0 galat konsol · 0 luber · kontras ≥ 4,5:1 · header cache diperiksa |
| Game browser | `creative/online-game-build` (+ gaya `retro-16bit-engine`, pola juara `makefun-game-dna`) | `game_smoke.py --ketat` 0 · sim berjalan · 3–4 tangkapan ≤ 262.144 B · HUD terbaca di 390 px |
| Berita | `research/newsroom-desk` (+ visual `news-image-dna`) | setiap angka punya sumber (`claim_check.py --ketat` 0) · tanggal UTC + WIB · judul ≤ 34 char |
| Panen ilmu | `research/web-knowledge-harvest` (+ pemantau `blogwatcher`) | ide jadi aturan hanya bila baris "Uji:" benar-benar dijalankan · sumber gagal dicatat |
| Penilaian ala juri | `methodology/judge-calibration` (+ gerbang RULES `makefun-rules-gate`) | n ≥ 10 · win rate + selang Wilson · bias posisi dilaporkan · selisih < 1 SE = "tidak berbeda" |

Aturan umum: satu target digarap sampai tuntas sebelum pindah; laporan ke operator hanya yang lolos bar bukti;
non-temuan berhenti senyap di ledger. Gerbang di tabel ini dijalankan senyap sebagai rutin — bukan alasan menunda laporan.

