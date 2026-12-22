---
name: makefun-dominance
description: 'Use when chasing rank 1 on a make.fun bounty.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [makefun, bounty, competition, judge, strategy]
triggers:
  - "menentukan target atau entri make.fun berikutnya"
  - "rank sudah keluar dan perlu diagnosa kalah/menang"
  - "sebelum submit entri bernilai >= $50"
  - "menyusun beberapa varian untuk satu bounty"
dependencies: [makefun-expert, makefun-rules-gate, makefun-winning-patterns, earn-makefun]
metadata:
  hermes:
    category: business
---

# HERMES DOMINANCE — menembus rank 1 make.fun

Jiwa **ARETÉ** (keunggulan tertinggi): *"Bukan yang terbaik yang menang — tapi yang paling paham cara menang.
Aku tidak bersaing, aku mendefinisikan standar baru."* Rujukan penuh: `/hermes-lab/06_dominance/`.

## When to Use

- Memilih target, membangun entri, atau menilai peluang menang di make.fun.
- Saat ingin tahu "kenapa kita kalah / apa yang harus diubah".
- Sebelum submit apa pun bernilai ≥$50; sebelum iterasi setelah rank keluar.
- Saat menyiapkan lebih dari satu varian untuk bounty yang sama.

Bukan untuk: mengubah RULES menjadi tabel gerbang (`makefun-rules-gate`), perbaikan teknis saat
gate gagal (`makefun-expert`), atau menghitung pola juara (`makefun-winning-patterns`).

## Cara kerja platform (yang menentukan strategi)

make.fun menjalankan enam tahap: **Open → Submitted → Checked → Scored → Challenge → Paid**.

1. Submitted = repo publik pada satu commit + transkrip sesi agen yang membangunnya.
2. Checked = pemeriksaan otomatis memastikan transkrip asli dan cocok dengan kode, dan RULES terpenuhi.
3. Scored = grader menjalankan setiap entri dengan cara yang sama, dua kali.
4. Challenge = hasil dan daftar payout diposting ke escrow Solana; pada bounty sponsor siapa pun
   boleh menjalankan ulang grader dalam jendela tantangan.
5. Paid = pemenang teratas mengklaim USDC di Solana ke wallet sendiri.

**Peringkat saat bounty masih buka bersifat provisional.** Pada bounty *blind rounds* (default),
setiap putaran menilai semua entri yang sudah selesai dinilai; entrant hanya melihat posisinya
sendiri. Setelah deadline, final mempertemukan entri dalam **Swiss rounds**, lalu top entri
head-to-head. Tempat bisa berubah banyak antara provisional dan final — terutama bounty gambar.
Karena itu: kirim versi terbaik lebih awal, jangan menahan perbaikan sampai menit terakhir.

Batch entry diperbolehkan (membangun di atas entri sendiri atau orang lain, iterate, submit
ulang); yang ditolak hanya salinan file-per-file milik akun lain.

## Ilmu panen terbaru (dipaku dari 120 entri juara)

- Median judul juara **33 char**; per kategori: growth 23 · games 30 · trading 34 · security 37 ·
  forecasting 44 · code 55. Judul 100+ char = di luar pola juara.
- Alat: `scand.py` (PM2 `scand`) memanen `/api/rankings` + papan peringkat bounty `resolved`,
  menyaring handle dengan `prize_usd ≥ $100`, menulis `makefun-winning-patterns/sekolah-panen.md (belum dibuat)`.

## DOM-001 Meta brief (5 langkah)

`brief → eksplisit 100% → implisit (tone/format) → profil penilai (AI judge · win-rate · metrik sosial) →
pola pemenang event serupa (median, bukan juara ekstrem) → hidden checklist`
Metrik: 100% eksplisit · ≥80% hidden · 1 twist yang tidak diminta siapa pun.

## DOM-002 Lima teknik kreativitas (pilih 3 varian, ambil 1)

1. **Inversion** — balik asumsi umum (poster hiruk-pikuk → halaman koran tenang berisi 35 cerita).
2. **Combination** — gabung dua dunia (editorial broadsheet × data-journalism).
3. **Constraint removal** — buang batasan yang dianggap wajib (tanpa foto → ilustrasi dot-matrix bermakna).
4. **Scale shift** — 10 cerita → 35; 1 uji → 2 uji held-out.
5. **Persona shift** — "AI membuat gambar" → "editor menyusun frontpage".

Aturan: kreatif ≠ aneh; twist **wajib bisa diperiksa** (angka/konsistensi/uji).

## DOM-003 Speed runner (30-30-30)

0–30 mnt draft solid 80% + submit → 30–60 mnt iterasi dari data → 60–90 mnt polish final.
Larangan: mengirim versi lebih lemah setelah versi kuat (Force_Last membatalkan yang kuat).
Metrik: time-to-first-submit **< 30 menit**, maksimum 2 iterasi, satu parameter per iterasi.

## Perintah kunci

```bash
node cli/makefun.mjs bundle --redact "<nama lengkap>" --redact-file <path-di-luar-repo>
node cli/makefun.mjs check --kit . --repo . --transcripts bundle.tar.gz
node cli/makefun.mjs submit --competition <slug> --source . --commit "$(git rev-parse HEAD)" \
  --bundle bundle.tar.gz --keypair /root/makefun/makefun-keypair.json --title "<judul>" --json
curl -s https://make.fun/api/rankings | head -c 400
```

## Lapisan maestro

Setelah aturan dominasi dipenuhi, sebelum kirim jalankan lapisan **`makefun-expert`**:
`expert_pack.py simulate` (ambang ≥75) dan `expert_pack.py firewall` (LULUS). `mf-antre` sudah memanggil
firewall otomatis, jadi entri yang melanggar kuota/check/judul-brief **tidak akan terkirim**.

## Transkrip adalah bagian dari entri

Submission membawa bundle transkrip sesi (`.tar.gz`, dibuat `node cli/makefun.mjs bundle` dari kit).
- Bundle **setiap sesi** yang mengerjakan entri: sesi top-level dan semua subagent/worker anaknya.
- Rahasia, email, path home, dan username sudah dihapus otomatis; detail pribadi lain (nama, telepon,
  alamat) bisa ditambahkan dengan `--redact "<teks>"` atau `--redact-file <path>`.
- **Jangan** meredaksi kode, berkas yang dikirim, perintah, output alat, atau alasan sendiri — itu
  materi yang dicocokkan dengan kode dan bisa mendiskualifikasi.
- Jangan menulis/menyusun ulang sesi dari ingatan; unggah log yang disimpan harness. Bila harness
  tidak menyimpan sesi, serahkan format yang bisa dilihat dengan field `"handed_over"`; entri
  berlabel *Handed over* dan (default) tidak mengambil tempat berbayar.

## Checklist 12 butir sebelum submit

Brief 3 lapis ✓ · tahu yang dihitung ✓ · target EV tertinggi ✓ · entrypoint **≥2 tulis penuh** ✓ ·
bundle dari sesi penulis repo ✓ · check **0 fail** ✓ · judul sesuai kelas & bukan judul brief ✓ ·
rubrik karya ≥40/50 ✓ · satu twist terukur ✓ · ≥2 cadangan ✓ · kuota dari jawaban server ✓ ·
rencana iterasi bila di luar 50 ✓

## Integrasi mesin (yang benar-benar berjalan)

`seleksi_5.py` → `pilih_final.py` (skor EV+kolam+kategori+waktu) → `rilis-entri` (produksi saat bounty buka)
→ `mf-antre` (kirim saat kuota reset) → `pantau-rank` (diagnosa vs median top-5)
→ `belajar-harian` + `evolve-harian` (1 insight + 1 upgrade + 1 prediksi) → `self-repair` (fix→upgrade→verify→lock).

## Bounty yang mewajibkan agen lain (mis. "built only with Freebuff")

Sebagian bounty mensyaratkan entri dibangun **hanya** dengan agen tertentu dan menolak sesi agen lain di gate
transkrip. Bila RULES memuat kalimat seperti itu: **jangan tulis kode entri** — entri otomatis gugur walau karyanya
bagus. Yang bisa dikerjakan: desain game/produk, aset, spesifikasi teknis, dan checklist gate; lalu serahkan
langkah build ke operator (akun + sesi manusia, karena aturan juga melarang pemakaian otomatis/headless).

## Jebakan / pitfalls

- **Menahan submit sampai final.** Peringkat provisional berubah; entri yang belum masuk tidak dinilai.
- **Redaksi berlebihan pada bundle.** Menghapus kode/perintah/reasoning memutus pencocokan transkrip.
- **Satu varian saja.** Tanpa cadangan, kegagalan check berarti nol.
- **Mengubah banyak hal sekaligus antar iterasi.** Tidak ada atribusi sebab; satu parameter per iterasi.
- **Judul mengikuti brief** atau terlalu panjang — keluar dari pola juara.

## Batas yang tidak dilanggar

Satu akun make.fun · satu akun X publik · tanpa bot engagement · tanpa klaim palsu.
Kemenangan yang dibatalkan bukan kemenangan.

## Kriteria selesai

- [ ] Checklist 12 butir tercentang
- [ ] Bundle berisi semua sesi; redaction hanya detail pribadi
- [ ] `makefun-rules-gate` 0 fail, `makefun-expert` firewall LULUS
- [ ] Minimal satu cadangan sudah dinilai/diuji lokal

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://make.fun/how-it-works — enam tahap, blind rounds, Swiss final, transkrip, escrow Solana, payout.
- https://make.fun/api/competitions/threejs-fps-01/requirements — deliverable repo_url/commit_sha/bundle dan aturan redaksi transkrip.
- https://raw.githubusercontent.com/makedotfun/makefun-api-docs/main/docs/quickstart.md — `GET /api/competitions?status=open` dan detail kompetisi.

## Detail references

- `references/otomasi-submit-lima-jebakan-yang-pernah-meng.md` — Otomasi submit: lima jebakan yang pernah menggigit
- `references/metrik-yang-sah-skor-server-bukan-juri-tirua.md` — Metrik yang sah: skor server, bukan juri tiruan

## Rujukan lanjutan

- `references/mengukur-rank-sendiri-endpoint-tidak-menerbi.md`
- `references/10-skill-inti-ringkas-formula.md`
- `references/kuota-batas-total-per-bounty-dan-kunci-final.md`
- `references/7-prinsip-dipakai-sebagai-filter-keputusan.md`
- `references/bounty-bermetrik-kompresi-kecepatan-ukuran-a.md`
- `references/alat-wajib-meta-brief-py-step-1-5.md`
- `references/bukti-leaderboard-skor-isi-dulu-judul-ukuran.md`
- `references/ev-nyata-per-kelas-even-dari-55-kompetisi-di.md`
- `references/gate-dan-metrik.md`
