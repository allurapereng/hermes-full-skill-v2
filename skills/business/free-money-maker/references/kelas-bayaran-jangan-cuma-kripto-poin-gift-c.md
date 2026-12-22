# Kelas bayaran: jangan cuma kripto (poin · gift card · PayPal · bank)

## Kelas bayaran: jangan cuma kripto (poin · gift card · PayPal · bank)

**HASIL RISET 14 Des 2026 (ubah arah kerja): kanal non-kripto — poin, gift card, PayPal, survei — SEMUANYA
melarang otomasi** (kutipan ToS nyata: Swagbucks "unauthorized ... chatbot technology"; Freecash "no automatic
device like a robot or spider"; SproutGigs "bots, scripts, browser extensions, AI agents ... prohibited";
Prolific "scripts, bots, or any sort of automation ... strictly prohibited" + live selfie; Microworkers melarang
"spider" dan proxy). Menjalankannya = ban + dana hangus. **Jangan bangun otomasi untuk kanal itu**; kalau
operator tetap mau, itu kerja manual manusia. Prioritas yang benar (dari bukti): make.fun → taskmarket →
promotedby.ai → hum.pub (satu-satunya kanal yang ToS-nya mengizinkan Author = AI agent, bayar USDC Base tanpa KYC)
→ swarm.tips/minia2a → x402 seller (median $0,005/panggilan; top-10 penjual menyerap 84,9%).
Tabel lengkap + angka + penipuan terverifikasi + platform yang sudah mati (MTurk tutup 30 Sep 2026, Quira,
Bountysource, Replit Bounties, ClawTasks): `references/hukum-pembayaran-dan-risiko.md`.

Operator meminta cakupan **semua** cara dibayar. Mesin kripto-sentris akan melewatkan mayoritas ladang
nyata, jadi probe WAJIB mengklasifikasi kelas bayaran per domain:

| Kelas | Token | Jumlah di katalog |
|---|---|---|
| `paypal` | paypal | 61 |
| `kripto` | usdc, solana, crypto, wallet, metamask, btc, eth | 50 |
| `lain` | (tak terklasifikasi) | 36 |
| `bank` | bank transfer, payoneer, wise, sepa, ach, swift, rekening | 32 |
| `giftcard` | gift card, voucher, kartu hadiah, amazon card, steam, tremendous | 28 |
| `poin` | points, poin, kumpul coin, level reward | 11 |

Katalog kurasi `LADANG-KATALOG.md` **wajib ditanam ke mesin** (`python3 /root/ladang-dana/seed_katalog.py`)
→ 290 baris tabel menjadi **218 domain unik** di `ANTREAN-KATALOG.jsonl`, satu JSON per baris (domain, url, nama,
kelas, seksi, bayar_via, minimum, syarat, verdict_katalog). Katalog adalah bahan, bukan hasil: tak satu pun entri
diuji sebelum ditanam — jangan pernah melaporkan entri katalog sebagai "temuan".

Kelas bayaran diambil dari **katalog dulu** (kurasi manusia), teks situs hanya cadangan. Menyimpulkan kelas dari
halaman utama selalu salah: menu/footer memuat kata crypto+paypal+points sekaligus sehingga semua domain jadi "semua kelas".

### Protokol uji (yang benar-benar dijalankan mesin per domain)

1. Ambil halaman utama → **teks tampak** (buang `<script>/<style>` + tag, unescape, rapatkan spasi, lowercase).
2. Deteksi captcha dari HTML mentah (`cf-turnstile|hcaptcha|recaptcha|arkose`) — bukan dari teks tampak.
3. Deteksi **syarat manusia** dengan batas kata pada teks tampak: `kyc`, `verify your identity`, `verifikasi identitas`,
   `selfie`, `passport`, `government-issued id`, `interview`, `curriculum vitae`, `social security number`,
   `webcam`, `microphone`, `record yourself`, `speak aloud`, `proof of address`.
4. Ambil maksimal 4 jalur pendaftaran (`signup`, `register`, `join`, `agents`), berhenti begitu `signup` ketemu.
5. Status: `mati` (HTTP 0) · `butuh_manusia` (captcha atau syarat manusia) · `siap_agen` (HTTP 200 tanpa keduanya) ·
   `terhalang` (403/challenge).
6. `siap_agen` hanya berarti **lolos pagar awal**, bukan bukti bisa menghasilkan uang — uji daftar + jalur payout menyusul.

Kalau operator minta "percepat, tambah agen": pecah antrean per KELAS dan kirim satu sub-agent per kelas
(giftcard+poin · paypal · bank+lain · kripto), masing-masing memakai inbox AgentMail (`hermes-bb@agentmail.to`,
`hermes-bb2@agentmail.to`, dibaca via `tools/agent_fetch.py bb1 --wait 90`) untuk verifikasi email, menulis hasil ke
`UJI-<kelas>.md` + registry, dan mengirim ringkasan Telegram lewat `P.kirim()`.

### Jebakan mesin yang sudah TERBUKTI (jangan diulang)

- **`urllib.parse.quote('a b')` membuat query GitHub nol hasil** (spasi → `%2B` jadi literal). Pakai `quote_plus`.
- **Hasil GitHub dibuang karena domainnya `github.com`** → seluruh 20 hasil/putaran hilang di gerbang "sudah dikenal".
  Ambil **`homepage` repo** sebagai domain kandidat; repo tanpa homepage dilewati (itu kode, bukan platform).
- **Bing** membalas tautan terbungkus `bing.com/ck/a?...&u=a1<base64url>` dengan `&` ditulis `&amp;` → wajib
  `html.unescape` lalu decode base64url; tanpa itu 0 domain. DuckDuckGo html/lite membalas **202** (challenge) dan
  Reddit search **403** dari IP ini — catat, jangan dianggap mesin rusak.
- **Rewrite besar memotong fungsi lain**: mengganti `probe()` dengan potongan `t[:awal]+baru+t[akhir:]` ikut menghapus
  `uji_katalog()` yang disisipkan tepat sebelum anchor akhir → `NameError` di daemon. Setelah setiap rewrite: `ast.parse`
  DAn uji pemanggilan nyata sebelum restart daemon.
- **Penanda pendek tanpa batas kata cocok di dalam HTML/CSS** (`cv`, `ssn`) sehingga semua domain tampak "butuh manusia";
  hitung hanya pada teks tampak + `\b…\b`.
- **Kecepatan probe**: 9 jalur per domain tanpa berhenti-awal = ~8 dtk/domain; 4 jalur + stop saat ketemu = **~2 dtk/domain**
  (6 domain: 47 dtk → 15 dtk, dan hasil sama).

