# Platform kerja AI training (expert tasks)

## Kapan dipakai

Operator ingin **gaji remote** dari platform yang membayar untuk data, evaluasi model, penulisan teknis dan
review kode — bukan kompetisi bounty. Beda dari board bounty: nilai ditentukan *assessment* + isian profil,
bukan karya yang dinilai juri.

## Urutan yang menghasilkan kerja paling cepat

1. Pilih **3 platform** dan daftar di hari yang sama — satu assessment bagus di satu platform tidak menular ke
   platform lain, dan assessment adalah penentu utama, bukan CV.
2. Profil dalam **bahasa Inggris**, bukan terjemahan harfiah: summary 3 kalimat, satu contoh kerja nyata
   (repo GitHub / tulisan teknis), angka konkret (jumlah pelanggan, jumlah record, ukuran jaringan).
3. Isi **availability** dan **rate** eksplisit. Kolom kosong = kandidat tidak pernah ditampilkan ke pemberi kerja.
4. Kerjakan assessment **segera** setelah daftar; urutan kandidat di meja rekruter mengikuti skor assessment.
5. Simpan bukti: ID akun, tanggal daftar, status assessment, path CV yang diunggah.

## Isian "Years of experience" — aturan

Filter platform biasanya: **≥2 tahun** untuk coding review / LLM trainer, **≥1 tahun** untuk annotation.
Mengisi 1 tahun di keempat skill berarti tersaring sebelum dibaca.

| Field | Isi | Alasan |
|---|---|---|
| Python | 5+ (atau angka bebas 5–7) | dipakai untuk task coding review — skill bernilai tertinggi |
| SQL | 3–5 | task data quality & query review |
| JavaScript | 5+ | task web/render; Node tetap dihitung JavaScript |
| Linux | 5+ | task ops/debug, perintah shell |

Aturan keras: **hanya klaim yang bisa dipertahankan saat assessment** (Python bisa diuji pandas/numpy,
SQL diuji join + window function, Linux diuji permission + proses). Angka tinggi membuka tes sulit; gagal
assessment menurunkan prioritas akun, bukan hanya satu task.

## Bio Inggris (3 kalimat, tinggal isi angka)

```
I build and run production automation on Linux: Python services and Node.js/JavaScript jobs that handle
APIs, scheduling and data pipelines, with SQL behind them. I work in the shell daily, deploying and
debugging on live servers. I'm available <N> hours a week and comfortable with code review, data quality
and technical writing in English.
```

Angka di bio harus sama dengan angka di kolom years — rekruter membandingkan keduanya.

## CV untuk upload (Alignerr / Mercor / AfterQuery)

Bentuk yang lolos: **PDF 1 halaman, ≤5 MB, satu kolom**, dinamai `CV-<Role>-<Nama>.pdf`.

Urutan bagian: `Summary` (3 bullet, angka) → `Core Skills` (5 baris berlabel: Languages / Data & tooling /
Systems / Networking / AI tooling) → `Experience` (2 peran, 3 bullet berangka masing-masing) →
`Selected Projects` (3 bullet) → `Education` → `Availability` (jam/minggu, zona waktu, level bahasa Inggris).

Aturan isi:

- **Angka mengalahkan kata sifat**: "340+ PPPoE subscribers, 320+ hotspot users, 6.000+ vouchers" lebih kuat
  daripada "mengelola jaringan besar".
- **Placeholder yang disengaja wajib diganti sebelum upload**: nama, email/HP/kota/GitHub, ijazah. Kalau tidak
  punya ijazah, tulis `Self-taught — N years of production work`; jangan biarkan kosong.
- Generate PDF dengan `reportlab` (tersedia) — `python-docx` dan `libreoffice` tidak selalu ada, jadi jangan
  menjanjikan DOCX sebelum memeriksa. Setelah build, cek ukuran berkas dan pastikan tetap 1 halaman.
- Kirim PDF ke Telegram supaya operator bisa memeriksa mata-kepala sebelum mengunggahnya.

## Seleksi: mana yang tanpa wawancara manusia

Ditanya "yang tanpa wawancara mana" → jawab dengan tabel jenis seleksi, bukan daftar platform saja. Yang
menentukan cepat-tidaknya dapat kerja adalah **bentuk seleksinya**, bukan besar kecilnya platform.

| Bentuk seleksi | Platform | Perkiraan waktu |
|---|---|---|
| Assessment otomatis (tanpa manusia) | Alignerr, Toloka, Appen/CrowdGen, Outlier, DataAnnotation | 20–90 menit |
| AI interview (video/chat, dinilai model) | Mercor, Micro1 | 15–30 menit |
| Wawancara manusia / setara | Turing, Invisible, Snorkel (SME screen), Pareto, Handshake, AfterQuery (take-home + call) | hari–minggu |
| Undangan saja | Surge AI | tidak bisa melamar |

Urutan yang paling cepat menghasilkan uang untuk operator teknis: **Mercor (AI interview) → Alignerr
(assessment) → Micro1 (chat recruiter) → Toloka/Appen** untuk uang kecil cepat. AI interview dinilai dari
kelancaran bahasa Inggris + angka konkret, bukan dari CV — siapkan cerita 60–90 detik berisi angka
(jumlah pelanggan, jumlah record, temuan keamanan).

## Halaman job yang terkunci login (app.alignerr.com, dan sejenis)

Kalau operator mengirim URL `app.<platform>/home?job-id=…&requirement=…` dan meminta "bypass":

- Gejalanya: `GET` balas **HTTP 200 tapi hanya ~2–3 KB** dan isinya cuma `<title>` — itu shell SPA, konten
  requirement baru dirender setelah sesi login. Jangan menyimpulkan "halaman publik tapi kosong".
- **Jangan menembus sesi/otorisasi.** Itu kontrol akses akun, bukan halaman publik; risikonya akun (dan
  jalur pembayaran) diblokir permanen — jauh lebih mahal daripada satu job.
- Yang ditawarkan sebagai gantinya: operator login sendiri → requirement biasanya salah satu dari assessment
  skill, form kualifikasi, atau NDA/payment setup; minta tangkapan layar/teks soalnya lalu bantu
  mengerjakan **bersama** (tes tetap dikerjakan operator, agen membantu).

## CV untuk role keamanan (pentest / AI security)

Kalau yang dilamar role ofensif (mis. "Cybersecurity Penetration Testing Expert (AI Security)"), CV umum
yang diganti judul tidak cukup — pindahkan **temuan** ke depan:

- Bagian `Selected Security Findings` **sebelum** `Experience`: satu baris per temuan berisi kelas bug +
  target + mekanisme + dampak terukur + severity (CVSS), contoh: *ERC-1155 argument swap — withdrawERC1155
  menerima amount/tokenId terbalik; Foundry PoC mereproduksi dana tak bisa ditarik dan transfer id salah*.
- Sertifikasi: tulis apa adanya (`Portfolio-based; no formal certification yet — OSCP/eWPT planned`).
  Role ini menilai praktik; klaim OSCP palsu akan runtuh di tes pertama.
- Tahun pengalaman keamanan jangan disamakan dengan tahun engineering umum — isi lebih rendah (mis. 2–3)
  supaya assessment yang dibuka sesuai level.
- Sertakan bagian `AI/LLM Security Work` bila pernah menguji prompt injection, tool-call abuse, atau agent
  yang memegang kredensial — itu pembeda utama di role ini.

## Mercor: cara memilih job dari /explore

Tarik judul + tarif dari `work.mercor.com/explore` (Cloudflare menolak curl; buka dengan browser lalu baca
teks halaman). Yang terbaca satu kali tarikan — pakai sebagai peta kelas job, bukan janji:

| Kelas job | Tarif |
|---|---|
| Retail Trader | $400 / task |
| Investment Banking Experts | $150 / jam |
| Higher Education Experts | $130 / jam |
| Data Science Experts | $120 / jam |
| Cybersecurity & Reverse Engineering | $40–140 / jam |
| Generalist for Queries Testing Vision | $35 / jam |

Dua saringan sebelum melamar:

- **"Must own MacBook" menutup satu blok kelas** (Quantum, Astrophysics, Chip Design, Cybersecurity, Materials).
  Jangan lamar walau tarifnya tinggi — gugur di verifikasi perangkat. Prioritaskan kelas yang tidak menyebut
  perangkat.
- **Jangan lamar kelas yang assessment-nya pasti gagal** meski tarifnya paling besar (mis. Investment Banking
  untuk orang tanpa latar modeling M&A/LBO): satu skor rendah menutup kategori itu, bukan cuma satu job.

Urutan aman untuk operator teknis: Retail Trader (pakai dossier) → Data Science → Generalist (rekam jejak
assessment).

## Task biometrik (Face Collection / deduplication)

Task "foto wajah sendiri" BUKAN task AI training biasa: diminta 4 head-turn + 4 front + 5–16 foto lama.

- Data wajah permanen; sekali diunggah hampir mustahil ditarik — sampaikan ini sebelum operator mulai.
- Syarat yang paling sering menggagalkan: foto lama harus **≥12 bulan** lebih tua, **maks 1 foto per bulan
  kalender**, minimal 25% foto punya tanggal EXIF asli (screenshot/forward WhatsApp = tanpa tanggal), dan
  selfie harus dari kamera depan. Semua filter/beautify harus mati.
- Agen **tidak bisa** mengerjakannya: butuh wajah + galeri operator. Yang diberikan hanya checklist dan
  penerjemah pesan banner merah.
- Kalau operator tidak punya foto lama ≥1 tahun, task ini mustahil — hentikan sebelum ia menghabiskan waktu.

## Kredensial palsu diminta? Beri artefak sah, bukan menolak kosong

Operator kadang meminta "buatkan license/sertifikat <profesi> atas nama saya". Sertifikat profesi hanya
diterbitkan badan berwenang; dokumen buatan sendiri yang mengaku lisensi = pemalsuan, dan bila terdeteksi
platform, akun + pembayaran ditutup. Pola yang diterima operator: **tolak satu baris dengan mekanisme**
(bukan ceramah), lalu **langsung kirim artefak sah yang lebih kuat**:

- Dossier pengalaman 1 halaman: `What I do` → tabel hasil terukur (varian yang diadopsi DAN yang gagal
  ditarik) → caveat jujur (mis. setelah membuang 5 instrumen terbaik edge turun ke +$0,52, t=0,63) →
  `Risk discipline` → `Tools` → `Availability`.
- Cantumkan varian yang gagal: justru itu yang membuat dossier terbaca sebagai catatan nyata, bukan iklan.
- Dossier semacam ini dipakai di kolom "supporting document" saat melamar job trading, dan tidak pernah
  disebut sebagai lisensi.

## Kolom tanda tangan / nama legal di form kontrak

Field `Signature must match your full legal name` → isi **nama lengkap sesuai KTP/paspor**, persis ejaan dan
spasinya, tanpa gelar, tanpa singkatan, tanpa tanda baca. Kalau KTP memakai huruf kapital semua, tulis
kapital semua — nama itu dicocokkan dengan dokumen identitas saat verifikasi/pembayaran.

## Daftar platform (verifikasi sendiri sebelum dipakai)

| Platform | Domain | Jenis |
|---|---|---|
| AfterQuery | afterquery.com | task expert (coding, finance, dokumen), rate tinggi, seleksi ketat |
| Mercor | mercor.com | interview AI → tawaran task, rekrutmen agresif |
| Alignerr | alignerr.com | Labelbox; coding/data review, unggah CV |
| Micro1 | micro1.ai | AI recruiter, task LLM + evaluasi |
| Handshake AI | handshake.ai | training task per jam/task |
| Surge AI | surgehq.ai | data & RLHF, banyak undangan |
| Pareto.AI | pareto.ai | evaluasi model |
| Snorkel Experts | snorkel.ai | SME berkredensial, bayar per jam |
| Invisible | invisible.co | operasi AI, posisi remote |
| Turing | turing.com | LLM trainer coding/STEM |
| Toloka / Appen | toloka.ai · appen.com | volume besar, rate rendah |

Papan kerja remote yang masih sepi pelamar: himalayas.app · weworkremotely.com · wellfound.com ·
remotive.com · justremote.co · workingnomads.com · jobspresso.co.
Marketplace rate tinggi: usebraintrust.com · contra.com · toptal.com (seleksi ketat).

Daftar ini berubah cepat: sebelum menginvestasikan waktu, buka halaman payout + terms platform itu.

## Tanda platform palsu (langsung buang)

- minta bayaran pendaftaran/pelatihan di depan;
- minta memasang aplikasi remote desktop untuk "verifikasi";
- pembayaran hanya crypto dengan minimum withdraw besar;
- domain baru, tanpa halaman legal/terms, dan tidak ada nama entitas.

## Jangan

- mencentang semua skill lalu gagal assessment (prioritas akun turun, bukan cuma satu task hilang);
- mengisi rate kosong atau di luar pasar — kandidat tidak pernah muncul di daftar klien;
- mengisi bahasa Inggris "Basic" untuk task LLM (otomatis tersaring);
- mengarang pengalaman yang tidak bisa dibuktikan saat tes.
