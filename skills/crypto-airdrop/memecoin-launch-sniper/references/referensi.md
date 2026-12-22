# Referensi

## Referensi

- `references/diagnosa-token-tidak-bisa-dijual.md` — keluhan "beli tapi gak bisa jual": Solana
  (mint/Token-2022, pool kosong, tangga quote Jupiter) **dan EVM/V4** (gate `isWhitelisted` + revert
  `Caller is not an operator`, wallet EIP-7702 tanpa gas, fee/hook pool yang bikin "price impact 95%",
  alignment calldata) + bentuk laporan & langkah yang ditawarkan ke operator
- `references/launchpad-detection-recon.md` — alamat program/akun terverifikasi (pump.fun, Raydium
  LaunchLab, StonkFun, Pons/RH Chain) + prosedur umum menemukan API launchpad dari bundle Next.js.
- `references/gate-data-sources.md` — cara murah & instan mengecek tiap gerbang masuk: umur akun X,
  umur domain, pemakaian ulang domain/handle **dan akun X (lewat ID numerik, tahan ganti nama)**, plus
  **hitungan EXACT koin yang pernah di-deploy wallet dev** dengan satu panggilan `getProgramAccounts`
  (offset 49) — lengkap dengan metode yang TERBUKTI GAGAL supaya tidak diulang.
- `references/entry-gate-floor-rise-and-liquidity.md` — menukar gerbang LEVEL ($ mcap) jadi gerbang
  KENAIKAN (% dari acuan per-token), lantai likuiditas lintas-launchpad, jebakan satuan persen/fraksi,
  jebakan gerbang-yang-mati-sendiri saat ambang level diset 0, dan jebakan acuan yang hilang kalau
  disimpan di wadah yang di-pop saat koin lolos ke antrean beli.
- `references/sniper-position-sizing.md` — model biaya round-trip lengkap (fee + dampak harga 2 arah
  + biaya tetap per transaksi), tabel terukur, titik optimal, dan rasio untung:rugi.
- `references/telegram-panel-notif-and-mcap-gate.md` — pitfall panel Telegram (notifikasi ketimpa
  refresh menu karena berbagi `msg_id`), gerbang mcap minimum + arah hijau/merah, reset hitungan PnL
  dari panel, cara menguji jalur produksi tanpa mengotori hitungan live, dan bentuk laporan status
  berkala yang diminta operator. Termasuk bukti live angka mcap & konsekuensi tunda-entry.
- `references/pons-v2-robinhood-ear.md` — menambah jaringan/launchpad BARU (Pons V2, Robinhood Chain)
  ke scanner: API publiknya + field-nya, jebakan sosial placeholder (`x.com/#0x<CA>`), rumus konversi
  mcap ke satuan internal, DUA pagar antrean beli, gerbang khas-Solana yang harus dilewati, jebakan
  tanggal RDAP 1-digit, dan cara menguji (indeks terpisah!) sebelum restart.
- `references/rh-pons-scan-dan-notif-dm.md` — telinga scanner RHC (semua koin RH baru,
  tanpa filter) + **pindah tujuan notif RH DM↔grup lewat peta `notif_chat_peta`** (hapus
  kunci = jatuh ke tujuan utama/grup, dan pagar antrean yang wajib disetel sebelum
  trafik grup naik), plus **dari mana angka mcap/liq koin RH yang benar diambil**
  (field `mc`/`liq` scanner `null` untuk semua koin; pakai helper berlapis) dan cara
  menambang route REST scanner dari HTML-nya.
- `references/loosening-entry-gates-and-scan-list.md` — melonggarkan gerbang masuk dan membangun
  daftar "scan koin baru": isi baris yang wajib ada (tanggal dibuat X & domain, jumlah koin dev,
  pemegang + top10, skor, mcap, liq), kenapa tanggal bisa kosong (gerbang timeout + cache gerbang
  yang menyimpan KEGAGALAN), dan cara mengujinya tanpa mengotori data produksi.
- `references/winrate-backtest-and-ear-health.md` — cara menganalisa winrate
- `references/holder-and-dev-info-in-notif.md` — notif "LAYAK BELI": kenapa `dev deploy` &`pemegang` tampil kosong (kunci `count` vs `dev_coins`, anggaran umur 2,5s), cara memfilter akun kurva & saldo-nol dari HITUNGAN TAMPILAN tanpa mengubah gerbang beli, tanda 🚨 DEV NGERI (1 pemegang ≥80%) yang wajib dihitung di satu penutup semua jalur, rantai cadangan on-chain → Jupiter → RugCheck, + 4 alat ujinya
- `references/dev-ngeri-and-notif-consistency.md` — tanda DEV NGERI (ambang `layak_top1_ngeri_pct`, bawaan 65%) dipasang di `_blok_koin` biar muncul di SEMUA notif; jebakan satuan acuan (mcap vs harga) yang bikin JOS NAIK tidak pernah nyala; aturan koin LAYAK dialihkan ke notif JOS (bukan "TIDAK LAYAK BELI"); saklar `mcap_rute_aktif`; cara uji `_blok_koin` tanpa jaringan
- `references/pumpdump-retro-and-recorder-caps.md` — sisir PUMP&DUMP retroaktif: mana sumber yang jujur (perekam lokal 20s vs candle Gecko yang cuma 6-13 menit), cacat batas perekam 80 sampel/300 koin + kunci config `pumpdump_max_sampel`/`pumpdump_max_koin`, aturan 7000/3800/60, + alat `sisir_pumpdump.py`/`sisir_gecko.py`
- `references/wallet-blacklist-filter.md` — filter wallet jahat: 2 lapis cek (ATA + enumerasi pemegang), fail-closed di jalur beli, fail-open di jalur jual, titik sambung di orchestrator, + prosedur tambah wallet manual 4 langkah
- `references/wide-network-scan-sources.md` — "telinga lebar" (scan SEMUA koin, bukan satu launchpad): pumpportal.fun WS + DexScreener untuk Solana; enumerasi factory V2 on-chain untuk Robinhood Chain karena RPC publiknya menolak `eth_getLogs` archive; wajib pagar anti-koin-ganda di `_on_token`
- `references/execution-proof-before-funding.md` — membuktikan jalur eksekusi beli/jual SEBELUM wallet diisi dana: koin & gerbang & quote asli, tx asli disimulasikan on-chain (`simulateTransaction`), arti penolakan `AccountNotFound` sebagai bukti, host swap Jupiter yang kena 429 + daftar host cadangan, format kunci di berkas wallet, dan uji mesin keluar offline (pemetaan TP% ke pengali harga)
- `references/panel-tombol-scan-ca-ke-list-jahat.md` — tool panel DM "scan CA → daftar wallet jahat":
  mode berbatas waktu, pencegatan teks SEBELUM jalur beli-manual, pembeli #1/#2 → daftar otomatis +
  `set_daftar()` tanpa restart; jebakan `callback_data` ketelan cabang `startswith` (gejala: tombol mati),
  jebakan urutan (CA malah kebeli), harness uji lengkap, dan disiplin hapus entri uji per-kunci
- `references/analisa-website-coin-larp.md` — tool analisa WEBSITE coin dari panel DM (`/larp`): pipeline 6 langkah (situs + config.js → RDAP → Wayback → X → verifikasi on-chain tiap alamat → agregator) yang semuanya tahan-gagal, cara skor klaim token yang dideklarasikan situs, jebakan LLM (helper HTTP tidak membawa `Authorization` → 401 menyamar jadi "LLM error"; kunci `.env` belum ada di `os.environ` sebelum `load_dotenv()`; model reasoning balas `content` kosong kalau `max_tokens` kecil), 6 titik sambungan panel, dan harness bukti (Panel asli + orkestrator palsu -> kirim beneran ke DM, lalu uji router 3 kasus)
- `references/telegram-freeze-dan-label-kuat.md` — label LAYAK BELI KUAT (3 syarat wajib: liq > $$1.490 · lolos anti-rug · lolos wallet jahat) + pembekuan antrean notif Telegram: 4 aturan label turunan (hitung setelah sumbernya jalan, satu sumber dengan tampilan, fail-closed, gerbang-tak-jalan ≠ lolos), cara uji lapis-2 dengan fungsi produksi asli, dan aturan buang kunci config yang sudah mati
- `references/pumpdump-wallet-tagging.md` — pump&dump (naik $10k -> jatuh $4k dalam 60s) auto-tandai pembeli #1 & #2 jadi wallet jahat + notif Telegram
- `references/bad-wallet-detection-gaps.md` — lubang deteksi: filter pemegang buta pada pelaku yang sudah kabur (wajib cek riwayat pembeli awal), RPC gratis tidak stabil (jangan pernah lapor "bersih" saat gagal baca), sumber cadangan RugCheck
- `references/fresh-wallet-detector.md` — detektor wallet FRESH (umur/tx sedikit + cuma pegang koin itu) untuk pembeli #1/#2 -> BOT JAHAT + notif; **kebijakan simpan: TANDAI DI NOTIF SAJA, jangan tulis ke daftar jahat otomatis** (fresh = kategori terbanyak & paling rendah sinyal, menenggelamkan sumber bernilai); jebakan umur saat riwayat penuh yang turun dari data
- `references/analisa-koin-layak-beli-temuan.md` — studi 1.344 koin LAYAK BELI: batas sumber data (DexScreener 30 mint/panggilan vs GeckoTerminal ~6 panggilan/menit; pump.fun & chart DexScreener MATI), hasil (92,7% di bawah harga rilis, 1,9% masih >=2x, 90,7% belum lulus kurva), TABEL band ciri yang nyata (umur akun X >7 hari 14,7% vs <=6 jam 2,6%; liq >$3k 11,4%; pemegang >60 13%), dan temuan penting: SKOR BOT tidak punya daya prediksi; **plus cara mengukur JENDELA TAHAN dari rekaman sendiri** (75 detik = 0 dari 877 koin pernah +20%; 15 menit jendela pertama yang positif; kurva datar = nol transaksi, bukan data rusak; probe aktivitas live pakai DexScreener `txns.m5`)
- `references/notif-flood-dan-rate-cap.md` — biang "bot telat notif" yang sebenarnya: antrean kirim dibekukan Telegram flood-ban (`retry_after` berjam-jam, pemicu burst 38 notif/menit); pola `_jaga_laju()` token-bucket + DIAM sampai bantasan lewat (bukan nembak tiap 30s) + antrean 1500 + put_nowait; cara hitung puncak notif/menit dari log; **plus diagnosa "grup sepi" 4 langkah (telinga vs notif-dibuat vs notif-terkirim vs uji kirim langsung), kuota per-chat & mitos ganti bot ID, klien keep-alive, dan harness uji setelan notif**
- `scripts/uji_notif_nyala.py` — harness: bangun objek panel ASLI dengan config asli + orkestrator palsu (cuma `.cfg`), cetak setelan efektif (batas laju / gambar / TTL / antrean), simulasi notif basi, lalu kirim SATU pesan lewat jalur kirim asli untuk membuktikan setelan + jalur ke grup hidup
 - `references/rug-label-and-rejected-coin-visibility.md` — koin tolakan gerbang risiko: WAJIB tetap TERCATAT di daftar/panel sementara notifikasi mandirinya cuma saklar; pola mematikan satu varian notif (satu koin = satu pesan) TANPA mematikan rekor + pengisian metrik, ditambah cara verifikasi pasangan-log
- `references/lane-naik-off-fokus-layak.md` — peta lane (NAIK / JOS / LAYAK / perekam dump) + cara mematikan lane NAIK dengan 3 titik aman (`naik_enabled`+`naik_notif`, pagar `notif_nyala()`, pulang awal `_notif_naik_awal`) dan cara verifikasinya; jebakan antrean hilang saat restart + jebakan docstring saat menempel pagar
  nyata: baris `MCAP-LOLOS` sebagai sumber angka masuk, `peak_ratio = 0%` (beli pas di puncak) = kelas
  100% rugi, tabel backtest ambang mcap, "harapan per koin", pagar atas mcap di 3 titik, checklist
  anti-salah-tuduh-bug (cocokkan jam beli vs jam patch), dan kesehatan telinga (413 sesaat, cap backoff
  ≤8s, hasil probe endpoint fallback).

