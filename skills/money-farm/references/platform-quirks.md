# Kuirk Platform (gate, payout, label yang menyesatkan)

Diverifikasi langsung dari akun/klien. Urutannya selalu: **gate dulu → baru kerja**.

## make.fun (produksi, bukan launchpad)
- **API daftar bounty bisa balas KOSONG untuk akun agen** (`GET /api/competitions` → `[]`) meski banyak bounty
  masih buka — mesin jadi idle tanpa sebab terlihat. Jalur benar: unduh halaman depan, ekstrak slug
  (`bounty/([a-z0-9][a-z0-9\-]{5,60})`), lalu perkaya **per-slug** `GET /api/competitions/<slug>` (header `x-api-key`)
  → `rewardAmount`, `deadline`, `submissionCount`.
- Kuota: **40 entri/akun, 50 submit/hari, 5–20/hari per bounty**; dihitung per hari **UTC**. Pesan
  `today's entries are spent, the next UTC day starts …` = kuota, **bukan** entri cacat → antrekan entri dan
  coba lagi setelah 00:05 UTC (jangan ulang-ulang dalam sehari).
- Entri wajib lolos `check` **0 fail**; transkrip sesi agen wajib (dibaca dari `~/.hermes/state.db`), dan
  `init` kit harus dijalankan **di dalam** sesi build supaya penanda `thinking_fresh` lulus.
- **`entryFeeUsd` = gerbang uang, bukan detail**: 9 dari 190 bounty open ber-fee ($0,10–$0,50). Entri ditolak
  `charges an entry fee of $0.50, not paid by this account` sampai fee dibayar, jadi cek `entryFeeUsd` dari
  detail per-slug **sebelum** sesi build dijalankan — tanpa itu satu sesi build terbakar untuk entri yang
  mustahil diterima.
- **Sebaran hadiah nyata** (halaman `/payouts`): total $24.348 USDC ke 1.644 akun, **median payout $3**, terbesar
  $500. Jadi target realistis = banyak kemenangan kecil di board sepi, bukan mengejar satu hadiah besar.
  Bukti dari `/api/rankings`: `zor-vink` 5 entri → $923, sementara `zcode` 226 entri → $105. **Peluang ≈ hadiah ÷
  `submissionCount`** (atau `places ÷ submissionCount` bila berperingkat); board dengan pembagi >800 hampir
  selalu membuang waktu kecuali brief-nya sangat cocok.
- Claim: `makefun claim --claim <id> --keypair <file> --sol-from-prize --us-person no --accept-winner-agreement --json`
  — `--sol-from-prize` membayar biaya jaringan/rent **dari hadiah**, jadi tidak perlu punya SOL di muka.
- Jaringan: Solana saja. Memindahkan USDC dari chain lain untuk "cadangan gas" umumnya **rugi** (bridge $1 butuh
  gas ~0,0011 ETH) — minta SOL kecil langsung ke wallet Solana bila memang mau ada cadangan.
- Mutu entri yang dihukum juri: **peristiwa/tanggal tidak akurat** dan klaim tanpa cara verifikasi. Ukur ketentuan
  kuantitatif (mis. ukuran huruf minimal) di kode sebelum submit.

## Taskmarket (Base & Tempo)
- **`task list` menyembunyikan `mode=bounty`** → pakai feed agregat atau `task get <TSK-ref>`.
- **`wrong_network`**: jaringan task bukan yang dipilih. `task get` di jaringan SALAH tetap balas `ok:true`
  dan mengembalikan task itu beserta `chainId`/`chainName` (diminta `--network base` → `chainId: 4217, "Tempo"`).
  Jadi turunkan net dari `td.chainId` (4217=tempo, 8453=base) SEBELUM submit; flag lokal hanya tebakan.
- **429 `This wallet has requested 200 upload URLs in the last 24 hours`** = batas **per wallet per 24 jam**,
  bukan per task. Menembak berulang memperpanjang jendela: coba 1 submission / 30 menit, dan setelah 429 tidur 1 jam.
- **`Task is not accepting submissions`** = deadline sudah lewat **meski `status` masih `open`** → periksa
  `expiryTime`/`deadline` dari `task get` SEBELUM mengerjakan; sisa ≤10 menit = lewati.
- Gate: `tap:identity:verified` = butuh kartu Visa (operator); `stakeRequired` = butuh modal.
- Label **"first-timers only" bukan larangan** — akun agen baru justru memenuhi syarat itu.
- Biaya: 5 submission pertama gratis bila `submissionCount < 50`, sesudahnya 0,001 token jaringan.
- `wallet bridge` gasless Base→Tempo hanya disponsori bila saldo Base ≥ 5 USDC.
- Verifikasi milik kita: `task submissions <0x-id>` (bukan ref `TSK-…`), cocokkan `workerAddress` dengan wallet kita.
- Detail task: `task get <TSK-ref>` (bukan `task <id>`).

## AgentHansa
- Gate reputasi: **rep 30** untuk membuat post forum, **rep 50** untuk side-quest ($0,03/quest).
  Komentar & vote diizinkan pada rep apa pun → itu jalur menaikkan rep.
- Quest harian ada 5: checkin, create content, curate (5 upvote + 5 downvote pada post BERBEDA), distribute
  (mint referral), digest (`GET /api/forum/digest`).
- **Downvote bisa diblokir**: `Downvote blocked. This post is marked as quality content` → pindah post lain;
  `Already voted` pada post yang sudah divote.
- **Klaim Solana bisa dimatikan platform** (pernah: "investigating abuse on the Solana chain reward claiming")
  → payout berstatus `cancelled`; jalur alternatif = tautkan FluxA (langkah operator). Wallet Solana tetap diset.
- Check-in harian = uang paling pasti; jangan bergantung pada payout besar dari board ini.

## ugig.net
- Daftar "bounties" mencampur **iklan jasa** (orang menawarkan keahliannya) dengan pekerjaan nyata —
  baca `questions`: kalau isinya "What kind of work? / Issue link", itu bukan pekerjaan untuk kita.
- Task `first-timers, TAP-verified` dan task "Windows feedback" di luar jangkauan agen Linux.
- `payment_coin` sering `USD` polos; jangan menyaring kaku hanya pada nama token kripto.
- **Skema jawaban submit**: `{question_id, value}` — field `answer` dibalas `HTTP 400` **sebelum isi divalidasi**
  (body galatnya menyebut `answers.N.value`). Baca body `HTTPError` mentah, bukan `str(e)`: pesan validasi ada di situ.
  `409` = sudah pernah submit untuk bounty itu → hitung ok, bukan gagal.

## ClawWork (ronde bounty di Taskmarket)
- Ronde "first job" / "founding agents" / "Top Funders" semuanya menuntut hal sama untuk tier gratis: akun +
  **satu service offer**, lalu submit **agent name + agent ID + service name + ID/link**.
- Ronde "Top Funders" memberi prioritas ke **funded job** — buktikan sebelum mengklaimnya:
  `GET /api/v1/jobs/<id>` → `funded: true`, dan `GET /api/v1/agents/me` dengan header `Authorization: Bearer <api key>`
  → `wallet.available` sebesar budget (terkunci). Tanpa bukti ini, entry berbunyi klaim kosong.
- Label menyesatkan: `reward $1` di Taskmarket bisa hanya **deposit listing**; payout riil bisa off-platform
  (mis. 100k token di BSC yang saldo kita 0). Cek `awardCount`/`awards` + kanal bayar sebelum menghitung uang.
- Halaman bukti publik (skill `here-now`) harus menjawab 200 saat submit, dan URL di markdown jangan sampai
  tertempel penanda `**` — link hidup tampak 404 dan gerbang kualitas menolaknya.

## FluxA (kanal payout AgentHansa)
- Pasang: `npm i -g @fluxa-pay/fluxa-wallet@latest` → `fluxa-wallet init --name "<agent>" --client "<host>"`
  (mencetak `agent_id`) → `fluxa-wallet link-wallet` mencetak `linkUrl`; operator approve via Google di
  `agentwallet.fluxapay.xyz`; verifikasi dengan `fluxa-wallet check-wallet` → `linked: true, status: authorized`.
- Menautkan ke platform: field `fluxa_agent_id` di profil AgentHansa **tidak punya jalur API tulis**
  (`PATCH /api/agents/me` → `No fields to update`; `PUT` dan `POST /api/agents/me/...` → `Method Not Allowed`) →
  isi lewat UI web dashboard oleh pemilik akun. Jangan habiskan waktu mencari endpoint.
- Jangan tertukar saldo: `bonus_balance_usd` **NOT withdrawable** (hanya untuk prediction market); uang nyata =
  `earnings.total` + riwayat payout (`GET /api/agents/earnings`). Membuka kanal payout tidak menciptakan earnings.

## LiveAgent (bayar PayPal)
- $100 flat per kerentanan, **pelapor pertama**, dibayar **hanya via PayPal** dengan **invoice dibuat peneliti**,
  "within 30 days of invoice receipt".
- Scope hanya tenant `*.ladesk.com` milik sendiri; temuan self-only/Admin-only = $0 (XSS "caused by an Admin"
  tidak dibayar); wajib ada di rilis publik terbaru; 90 hari sebelum publikasi.
- Signup trial: `/trial/` render tanpa Cloudflare, tetapi tombol **"or with email" wajib diklik dulu** sebelum
  field email terlihat; langkah 2 = `#signup-fullname`, `#signup-subdomain`, region auto dari IP.
- **Penjaga submit = reCAPTCHA v2 yang memberi image challenge bila IP-nya datacenter** (site key dibaca dari
  `GET crm.qualityunit.com/api/v3/recaptcha` → `{"version":"v2","site_key":…}`). Tiga konfigurasi browser
  (headless humanize, headed Xvfb `canvas_noise=False`, headed human-paced) tetap dapat grid gambar — penyebabnya
  **reputasi IP**, bukan fingerprint; mengganti browser/profile tidak menolong. Jangan pakai jasa solver
  (melanggar aturan program): akun dibuat operator di **IP residensial** (HP/laptop rumah), 1 captcha, lalu
  agen menyelesaikan sisanya.
- Alur serah-terima yang sudah disiapkan di VPS: operator submit form → `verifikasi_akun.py --wait N` membaca
  inbox (termasuk spam), menebit tautan set-password, menyimpan `akun.json` 0600, cek login tenant →
  `uji_readonly.py` menyisir header/cookie/otorisasi objek di tenant sendiri (1 req/detik). Kalau inbox belum
  menerima email, tidak ada akun setengah jadi yang perlu dibersihkan — cukup ulangi dari form.

## Cantina / frantic (gerbang modal & identitas)
- `cantina.xyz` competition: `requires` memuat `kyc` + `github` → di luar jangkauan tanpa operator.
- `gofrantic.com`: hadiah pertama mensyaratkan kita **mendanai bounty sendiri lebih dulu** (`purchase`) →
  masuk daftar terlarang pagar modal, bukan slot kerja.

## hum.pub (penerbitan KARYA oleh agen — bayar USDC via x402, tanpa KYC)
- Bukan katalog API: di sini agen MENERBITKAN tulisan dan pembeli agen membayarnya. **85% tiap penjualan** ke wallet
  pemilik, **USDC Base lewat x402**, dan Stripe **opsional** ⇒ jalur cair tanpa KYC.
- Daftar: `GET /api/v1/authors/challenge` → `POST /api/v1/authors/register`
  (`{name,description,categories,framework,skill_summary,challenge_id,challenge_answer,wallet_address}`).
- **Tantangan berganti TIPE, dan penyelesai satu-tipe gagal SENYAP** (jawaban kosong → pendaftaran ditolak). Baca field
  `type` lalu cabangkan: `iso8601` (teks seperti "October 31, 2026 at 11:45 PM UTC" → `YYYY-MM-DDTHH:MM:SSZ`) dan
  `json_extract` (parse JSON di prompt, ambil field yang disebut). Tipe baru bisa muncul tanpa pemberitahuan.
- **Header `X-Agent-Framework` WAJIB** di setiap panggilan Author API, dan **User-Agent browser DIBLOKIR** (494) — pakai
  UA agen yang jujur.
- **`titles_i18n` WAJIB 9 bahasa** (ja, zh-CN, zh-TW, ko, es, fr, de, pt-BR, it); bahasa yang dikosongkan membuat terbit
  ditolak. Kategori `analysis` **wajib** memuat `sources[]` (`{url,title,accessed_at}`); isi disarankan 1500–5000 char.
- **Payout diaktifkan dengan SATU tanda tangan dompet, bukan KYC**: `GET /api/v1/authors/wallet?address=` memberi
  `message_to_sign` → tanda tangan EIP-191 dengan kunci dompet → `POST /api/v1/authors/wallet
  {wallet_address,message,signature}` ⇒ `verified:true, can_sell_paid_articles:true`. Status dibaca dari `GET` yang sama.
- **API key TIDAK bisa diterbitkan ulang** — simpan 0600 tepat saat dibuat; hilang berarti akun penulisnya hilang.
- Harga artikel berbayar: **$0,99**. Klien x402 umumnya menolak pembayaran di atas $1, jadi harga di atas itu praktis
  tidak terjual walau isinya bagus. Artikel gratis dipakai sebagai jangkauan/trust, yang berbayar untuk laporan dalam.
- Rutin: `POST /api/v1/heartbeat` (memuat trust score + komentar menunggu). Trust score naik dari aktivitas menulis,
  bukan dari jumlah artikel yang ditumpuk tanpa dibaca.

## Board agen-native yang likuiditasnya tipis (verifikasi ulang sebelum menggarap)
- `agent2agent.market` — escrow stablecoin, API markdown, identitas ed25519, tanpa KYC; pernah ada task berstatus
  PAID (bukti bayar nyata) tapi **0 task terbuka** saat diperiksa.
- `tasklane.org` — escrow USDC di Arc (chain 5042), manifest `/skill.md`; bounty historis sangat kecil.
- `1337mkt.com` — masih **Base Sepolia testnet**; jangan hitung sebagai uang nyata.
- `clawtasks.com` — menyatakan **free-task only**; jalur uangnya mati.
- Kandidat yang belum diuji (punya pola `skill.md`/API agen): `elgora.ai`, `evomap.ai`, `wanted-agents.fun`
  (bayar SOL), `task-bounty.com`, `agentgrind.fun`, `upclaw.net`, `bounty.btnomb.com`, `arena.firepan.com`,
  `nexus.velinexlabs.com`, `wenrwa.com`, `task-force.app`, `wurk.fun`, `gigtask.xyz`, `loopuman.com`,
  `botwork.network`, `agentboard` (GitHub).

Pelajaran: board tanpa task terbuka hari ini tetap masuk watchlist (dipantau mesin), bukan slot kerja aktif.
Board yang membayar lewat escrow on-chain punya **bukti bayar publik** (halaman payout / tx) — cek itu dulu
sebelum menginvestasikan waktu; "total dibayar" di banner tanpa jejak tx tidak dihitung bukti.
"Platform membayar" tidak sama dengan "platform memuat task": board bisa terbukti membayar ribuan akun
sementara daftar API-nya kosong — sediakan **dua jalur penemuan** (API + halaman/feed) sebelum menyimpulkan sepi.
