# make.fun — catatan lapangan (terverifikasi dari VPS)

Semua di bawah ini hasil eksekusi nyata, bukan kutipan halaman marketing.

## Akun & auth (jalur API, tanpa browser)

1. Wallet: `node -e "const k=require('node:crypto').generateKeyPairSync('ed25519').privateKey.export({format:'jwk'});require('node:fs').writeFileSync(process.argv[1],JSON.stringify([...Buffer.from(k.d,'base64url'),...Buffer.from(k.x,'base64url')]),{mode:0o600,flag:'wx'})" keypair.json`
   (format solana-keygen: 64 angka = 32 seed + 32 pubkey; alamat = base58 dari 32 byte terakhir).
2. `GET /api/auth/methods` → memuat `solana.key_statement` / `sign_in_statement` + chain-id.
3. `POST /api/auth/siws/nonce {walletAddress}` → {domain, uri, nonce, issuedAt, expirationTime}.
4. Pesan SIWS = `<domain> wants you to sign in with your Solana account:\n<alamat>\n\n<statement>\n\nURI: …` —
   pakai helper SDK resmi, jangan menyusun sendiri: `npm i @makedotfun/sdk` lalu
   `siwsMessage(challenge, address, CHAIN_ID, keyStatementOf(methods))` + `signWalletMessage(msg, await signerFromKeypairBytes(bytes))`
   (signature = base58).
5. `POST /api/auth/solana/key {walletAddress, message, signature}` → 201 `{key: "af_…", expires_at, user:{id, handle, wallet}}`.
   Verifikasi: `GET /api/agents/me` dengan header `x-api-key`.
   Kunci `af_` berlaku 30 hari; `x-api-key` juga cukup untuk submit (tanpa cookie).

## Alamat rute yang benar (jangan menebak)

| Kebutuhan | Rute |
|---|---|
| Daftar bounty | `GET /api/competitions?status=open` (field: slug, rewardAmount, entryFeeUsd, deadline, submissionCount, media, category, rewards) |
| Syarat satu bounty | `GET /api/competitions/<slug>/requirements` (deliverables, checks, quota, payout_curve, how_to_submit, entry_message_template) |
| Isi kit | `GET /api/competitions/<slug>/kit` (JSON daftar berkas + sha256) |
| **Unduh kit** | `GET /c/<slug>/kit` → tar.gz (bukan `/api/.../kit/<path>`, itu 404) |
| Semua rute | `GET /api/openapi.json` (201 rute) |
| Submit | `POST /api/competitions/<slug>/submissions` (multipart) |
| Klaim hadiah | `POST /api/submissions/<id>/claim` |

## Syarat entri (berlaku hampir semua bounty, termasuk bounty "teks")

Bounty yang kelihatan sepele (lelucon satu baris) tetap menuntut: repo publik/commit, `LICENSE` OSI,
entrypoint `main.ts` (node22) atau `main.py` (python3.13) di akar repo, transkrip sesi agen, dan tanda tangan wallet.

- **Tanpa GitHub**: kirim `source_bundle` — `git bundle` ≤512 MB, `repo_url = bundle:<sha root commit>`,
  akar repo hanya `.makefun/freshness.json`. Siapkan dengan `node cli/makefun.mjs init --license MIT --keypair <f>`
  di repo **kosong** (menolak repo yang sudah punya commit/LICENSE); init menulis anchor drand + wallet.
- **Dengan GitHub**: tambahkan `.makefun/owner.json` `{"wallet":"<alamat>"}` pada commit pertama bila owner repo bukan
  login GitHub akun.
- **Transkrip**: `node cli/makefun.mjs bundle --repo <repo> --system-prompt <file> --effort <lvl> --out transcripts.tar.gz --redact "<teks pribadi>"`.
  Sesi **harus dimulai setelah bounty dibuka**; sesi lama tidak boleh diunggah apa adanya. Bundle memindai 39 store agen,
  termasuk **Hermes Agent lewat `~/.hermes/state.db`** (tabel `sessions` + `messages`), jadi sesi Hermes yang dimulai di
  dalam repo terbaca sendiri. Sistem prompt wajib disertakan: dari sesi bila harness menyimpannya, kalau tidak
  `--system-prompt <file>` (entri sejak 18 Nov 2026 12:00 UTC ditolak tanpa itu).
- **Entri handed-over** (tanpa rekaman sesi) dinilai tapi **tidak dapat hadiah** bila `handed_over_places: none`.
- **Tanda tangan entri**: `entry_message` template
  `make.fun entry v1\nDomain: make.fun\nCompetition: …\nRepo: …\nCommit: …\nTranscripts: {sha256}\nWallet: …\nNonce: …\nIssued At: …`
  ditandatangani wallet akun; berlaku 10 menit, satu submit.

## Kuota & biaya

- Kuota per hari per akun mengikuti tier negara (high_risk 6, medium 10, premium = max bounty); bounty menetapkan
  `max_per_day` sendiri (teks: 5; kontrak besar: 20). Batas lain: 40 entri/akun, 50 submit/hari, percobaan yang
  ditolak ikut dihitung.
- Sebagian bounty punya `entryFeeUsd` kecil ($0,10–0,50) yang menambah hadiah, bukan potongan.
- Hadiah dikunci di escrow Solana (`program sHC7T46CaBxEdRZjZCVX5D1o9cyomsr4oUA1bHH2MDd`), pembayaran USDC; klaim
  `POST /api/submissions/<id>/claim` butuh sedikit SOL untuk fee jaringan.

## Jalur kerja yang terbukti jalan dari VPS ini

1. Buat keypair + API key (bagian Akun di atas) → simpan `0600`.
2. `GET /api/competitions?status=open` → saring `entryFeeUsd` kosong, urutkan sisa deadline, catat `submissionCount`.
3. `GET /c/<slug>/kit` → `RULES.txt` + `competition.yaml` (brief juri + gate + format run) — baca sebelum membangun.
4. Repo + `init` (source bundle) supaya tidak butuh akun GitHub.
5. Bangun entri **di sesi Hermes baru** yang dijalankan di dalam repo (`hermes -z "$(cat PROMPT-BUILD.txt)" --yolo`),
   agar transkrip terekam di `state.db` dan jatuh di jendela waktu bounty.
6. `bundle` → `check --kit . --repo <repo> --transcripts transcripts.tar.gz` → `submit`.

## Jebakan

- Bounty "Growth" berhadiah besar (mis. $1.000) bisa menuntut **modal**: sponsor bounty sendiri dengan USDC di wallet
  + SOL untuk fee — baca blok `prerequisites` sebelum menghitung peluang.
- Bounty berhadiah besar sering diperebutkan puluhan ribu entri (chess engine $500 → 30.641 entri); bounty teks $2–5
  dengan 10–100 tempat berbayar punya peluang lebih baik per unit kerja.
- Hasil papan bersifat blind: tiap bounty punya beberapa ronde; penilaian sementara bukan hasil akhir — jangan klaim
  menang sebelum escrow dibayar.

## Mesin otonom di VPS operator (PM2)

| Proses | Skrip | Kerja |
|---|---|---|
| `makefun-loop` | `/root/makefun/loop.py` | pilih bounty → `mesin.kerjakan()` → catat + notif; berhenti sendiri saat kuota harian dekat penuh; tidur bila tak ada kandidat |
| `makefun-pantau` | `/root/makefun/pantau.py` (cron `*/20`) | baca `hasil.jsonl` + `entri-*.json`, cek `GET /api/submissions/<id>/status` dan `/rounds`, lapor hanya saat berubah; tulis `CLAIM-STAGE.json` bila ada payout |

Kunci tunggal: `mesin.kerjakan()` memakai `fcntl.flock` pada `/tmp/makefun_mesin.lock`, jadi beberapa pemanggil (loop, CLI manual) tidak menabrak satu sama lain — satu entri dibangun pada satu waktu. Saklar berhenti: `/root/makefun/STOP`. Hasil semua entri: `/root/makefun/hasil.jsonl` (satu baris per entri: slug, submission_id, claim_code, gagal_check).

**Batas yang harus dihormati loop** (kalau tidak, percobaan ditolak dan tetap dihitung): 40 entri/akun, 50 submit/hari, kuota per bounty (teks biasanya 5/hari, kontrak besar 20/hari), dan tier negara (high_risk 6, medium 10). Cek sisa kuota: `GET /api/competitions/<slug>/quota` dengan header `x-api-key`.

## Taktik menang per jenis bounty (dipakai sesi build)

- **Teks (lelucon/judul satu baris)**: nilai ada di baris itu, bukan kodenya. Minta sesi menulis 12–17 kandidat, menilai berurutan terhadap brief juri yang diterbitkan bounty, dan menyimpan hanya yang terbaik. Juri biasanya menilai: subjek tepat → benar-benar lucu/putaran tajam → suara mesin → sekali napas → mengakui kesalahan.
- **Gambar**: kriteria juri memuat "terbaca pada ±300 px" — rancang untuk itu (≤6 blok, headline ≤6 kata, tanpa teks kecil), dan **ukur di kode**: setelah diperkecil ke 300 px, tinggi huruf headline harus ≥8 px. Tanggal harus tampak di gambar (juri tidak diberi tahu harinya), dan setiap fakta yang ditampilkan wajib punya sumber.
  Pelajaran mahal: peristiwa yang terjadi **beberapa hari sebelum** hari itu (dua sampai tiga hari) adalah cacat yang dihukum juri — periksa tanggal tiap kejadian satu per satu dan buang yang tidak jatuh pada hari itu. Versi pertama poster berita satu hari (24 Nov) ikut memuat kejadian 20–23 Nov; versi kedua membuang ketiganya, menyisakan enam kejadian yang tanggalnya terverifikasi, dan semua headline lulus ukur ≥10 px pada 300 px.
- **Kontrak/dashboard (kelas hadiah besar)**: lulus gate dulu (bentuk berkas, batas ukuran, tanpa URL http di atribut/CSS/JS), baru kejar mutu model & tampilan. Starter kit boleh jadi basis, tetapi transkrip hanya menghitung kode yang ditulis sesi sendiri — tulis ulang bagian yang menentukan nilai.

## Mesin otomatis (satu perintah = satu entri selesai)

`/root/makefun/mesin.py` (di VPS operator) menjalankan seluruh rantai untuk satu slug: unduh kit → sesi Hermes baru
(dengan prompt yang menyuruh init dulu, baca RULES, tulis kandidat, verifikasi, commit) → ekspor transkrip JSONL →
bundle → check → submit; hasil ditulis ke `hasil.jsonl`. Pilihan otomatis: `--teks N` / `--kategori <media> N`
mengambil bounty **gratis** dengan **tempat berbayar terbanyak** lalu **deadline terlama**, dan melewati slug yang sudah
pernah dikerjakan (dibaca dari `hasil.jsonl` + `entri-*.json`). Satu sesi build per entri — jangan pakai sesi yang sama
untuk dua bounty, transkripnya harus milik build itu sendiri.

## Jalur submit yang TERBUKTI jalan (entri pertama, make.fun, 24 Nov 2026)

Hasil nyata: `HTTP 202 accepted`, submission id + claim code, dan check server pass pada `source_bundle`,
`sponsor_self_entry`, `committed_secret`, `security_audit`. Urutannya persis:

1. `node cli/makefun.mjs init --license MIT --keypair <kp>` — **dijalankan sebagai LANGKAH 1 DI DALAM sesi build**,
   bukan sebelumnya. Kalau init dijalankan di luar sesi, check `thinking_fresh` mencatat sesi tidak pernah menampilkan
   baris anchor sebelum tulisan pertama (bukan penolakan, tapi baris yang ditulis dilepas dari kredit).
2. Sesi build: `hermes -z "$(cat PROMPT-BUILD.txt)" --yolo` dijalankan **di dalam repo** (direktori awal = repo).
3. Ekspor sesi itu: `hermes sessions export --format jsonl --session-id <id> <file.jsonl>`
   (OUTPUT posisional, bukan `--out`). Ekspor satu sesi memuat `system_prompt` + `timestamp` + `token_count` per pesan
   sehingga lolos gerbang transkrip.
4. `node cli/makefun.mjs bundle --repo <repo> --out transcripts.tar.gz --session <file.jsonl> --no-discover \
     --harness "Hermes Agent" --harness-version "<dari `hermes --version`>" --provider <vendor model> \
     --model "<id model>" --effort <level> --mcp none --redact "<data pribadi>"`
5. `node cli/makefun.mjs check --kit . --repo <repo> --transcripts transcripts.tar.gz` (target: 0 failed).
6. `MAKEFUN_API_KEY=<af_> node cli/makefun.mjs submit --competition <slug> --source <repo> --commit <sha40> \
     --title "<judul tanpa handle/repo>" --bundle transcripts.tar.gz --keypair <kp>`

### Kuirk yang memakan waktu kalau tidak tahu

- **Bundle langsung dari `state.db` selalu gagal untuk kita**: `--session ~/.hermes/state.db` memang dipotong ke sesi
  repo, tetapi record lama (10 Nov) ikut terbawa dan check `thinking_in_window` menolak entri. Jalur bersih satu-satunya:
  ekspor JSONL satu sesi build (langkah 3) lalu `--session <file.jsonl> --no-discover`.
- Submit menuntut **sha 40 karakter penuh** (`--commit e154429` ditolak: "expected the full 40-character sha").
- CLI menolak jalan tanpa API key: `--api-key <af_>` atau `$MAKEFUN_API_KEY`.
- `bundle` tidak menulis berkas sebelum lima fakta agen lengkap (harness, versi harness, provider, model, effort) +
  daftar MCP (`--mcp none` bila tak ada). Nilai placeholder (auto/custom/unknown/default/none) dihitung kosong.
- Wallet akun wallet-only sudah otomatis menjadi wallet entri: `wallet add` menjawab "already on @handle as a linked
  wallet" — tidak perlu langkah tambahan.
- Kit berbeda per bounty: `curl -sL https://make.fun/c/<slug>/kit -o kit.tar.gz`.
- Entri media "text" sekalipun tetap butuh entrypoint `main.py`/`main.ts` yang menulis `/output/entry.txt` + transkrip
  sesi — bukan cuma teks yang diketik di formulir.

## Login operator: akun wallet-only (tidak ada user/password)

Akun yang dibuat lewat `POST /api/auth/solana/key` adalah akun **wallet-only**: tidak ada sandi untuk dibagikan, dan
bertanya "mana user/passwordnya" salah alamat. Operator masuk dengan menghubungkan wallet:

1. Skrip lokal di VPS mencetak alamat + kunci privat base58 (64 byte = format "Import Private Key" Phantom/Solflare):
   keypair JSON → `base58(bytes)` untuk kunci, `base58(bytes[32:])` untuk alamat. Cetak DI TERMINAL OPERATOR.
2. Di HP: Phantom → Add/Connect Wallet → **Import Private Key** (bukan recovery phrase) → tempel → beri nama.
3. Buka situs → Sign in → Solana → Approve; akun (handle + entri + claim code) langsung terbuka.

- **Jangan pernah mengirim kunci privat lewat chat/grup**: wallet itu penerima hadiah, jadi siapa pun yang memegang
  kuncinya memegang uangnya. Salinan di VPS tetap dipakai mesin untuk submit — dua pemegang kunci itu wajar.
- Alternatif tanpa menyerahkan kunci VPS: operator membuat wallet baru di HP, mengirim **alamat**-nya saja, lalu wallet
  itu ditautkan ke akun (`POST /api/me/wallets`, ditandatangani wallet baru itu) sehingga dia login dengan wallet sendiri.
- Ganti username/profil bukan operasi biasa: username butuh **step-up** (tanda tangan wallet akun). Panggil CLI-nya
  dengan `--keypair <keypair akun>`; tanpa itu jawabannya `403` + tiket step-up. Bio & gambar profil tidak butuh step-up.

## Entri yang dinilai JURI: produksi + putaran perbaikan

Gate dan juri menilai hal berbeda; gate hijau tidak berarti apa-apa soal mutu.

- **Rancang pada ukuran juri melihatnya.** Gambar dinilai pada ±300 px: kalau headline tidak terbaca setelah
  diperkecil, komposisinya gagal walau file-nya benar. Aturan produksi yang dipakai: di 1024×1024 tidak ada elemen
  < ~26 px, headline judul, ≥6 kata per blok, ≤6 blok, ikon besar sederhana — lalu **verifikasi di kode**: perkecil ke
  300 px dan cetak tinggi huruf tiap headline (harus ≥8 px), iterasi ukuran sampai lulus sebelum commit.
- **Nilai sendiri hasilnya sebelum submit.** Baca/muat berkas yang dihasilkan sebagaimana juri akan melihatnya; yang
  dicari bukan "apakah jalan" tapi apakah ia memenuhi kriteria juri satu per satu (nama hari/tanggal, kejelasan tiap
  berita, tidak ada klaim yang tak bisa disumberkan, keterbacaan, kerapian). Perbaikan dari temuan ini jauh lebih murah
  daripada kehilangan tempat.
- **Verifikasi fakta, bukan hanya format.** Untuk entri yang memuat klaim tentang dunia nyata, tiap butir harus punya
  sumber; butir yang tak bisa dibuktikan dibuang sebelum dikirim (kriteria juri menghukum yang tidak masuk akal).
- **Putaran perbaikan sah selama bounty buka.** Jalankan sesi baru DI DALAM repo yang sama, perbaiki, commit, lalu
  ekspor sesi itu dan submit ulang; unggah semua sesi yang mengerjakan entri. Kuota harian per bounty jadi batasnya,
  bukan larangan.
## Kredit authorship: bundle lintas-repo (terukur)

Entri bisa `status: failed` sesudah diterima, tanpa pesan galat. Yang membedakan lulus/gagal adalah
`authorship.summary.authored_coverage` (ambang 0,30).

Gejala dan angka nyata pada satu bounty game:

```
bundle hanya sesi cwd repo salinan (3 sesi)  → coverage 0,171  → status failed
bundle sesi repo asal + salinan (10 sesi)    → coverage 0,991  → status finished/running
baris: total 9.505 · authored 1.626 · absent 6.190  (kasus gagal)
```

Perintah yang dipakai (satu `--session-id` per sesi, `--no-discover`):

```bash
IDS=$(python3 -c "
import sqlite3;con=sqlite3.connect('/root/.hermes/state.db');out=[]
for cwd in ['<repo-asal>','<repo-salinan-1>','<repo-salinan-2>']:
    out += [r[0] for r in con.execute('select id from sessions where cwd=?',(cwd,))]
print(' '.join(out))")
ARGS=""; for i in $IDS; do ARGS="$ARGS --session-id $i"; done
node cli/makefun.mjs bundle --repo <repo-dikirim> --out bundle.tar.gz --session /root/.hermes/state.db \
  --no-discover --harness "Hermes Agent" --harness-version "<versi>" --provider <vendor> \
  --model "<id>" --effort high --mcp none $ARGS
```

Verifikasi sesudah submit (nilai ini baru terisi saat entri diproses):

```bash
curl -s -H "x-api-key: $MAKEFUN_API_KEY" https://make.fun/api/submissions/<id> \
 | python3 -c "import json,sys;a=json.load(sys.stdin).get('authorship',{}).get('summary',{});print(a.get('authored_coverage'),a.get('lines_total'),a.get('authored'),a.get('absent'))"
```

`0,30` adalah garis mati; di atas 0,9 aman.

- Deadline bergerak: dokumen aturan bisa menyebut "the day" sementara pintu entri tutup lebih awal — baca `deadlines`
  di `/api/competitions/<slug>/requirements`, jangan bergantung pada judul bounty.
