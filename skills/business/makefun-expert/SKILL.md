---
name: makefun-expert
description: "Use when preparing maestro-level make.fun entries."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [makefun, bounty, expert, judging, usdc, solana, firewall]
triggers:
  - "menyiapkan entri make.fun level maestro"
  - "simulasi penilai + firewall sebelum submit"
  - "alokasi 5 slot harian atau jam kirim make.fun"
  - "audit antrean sebelum kirim / juris5.py"
  - "provisional vs final judging make.fun"
dependencies: [python3, repo entri, RULES.txt, /root/makefun/juris5.py, alat expert_pack/firewall di ~/.hermes/skills/business/makefun-rules-gate]
metadata:
  hermes:
    category: business
---

# HERMES EXPERT LAYER — SOPHIA

> "Amatir bertanya 'apa yang harus saya lakukan?' · Juara bertanya 'apa yang lawan saya lakukan?'
> Maestro bertanya 'apa yang belum ada yang berpikir untuk dilakukan?'"

Rujukan penuh: `/hermes-lab/07_expert_layer/` (SOUL_EXPERT + 10 config + 10 skill EXP-001…010).

## When to use

- Sebelum mengirim entri bernilai ≥$50 (simulasi penilai + firewall wajib).
- Saat menyusun alokasi 5 slot harian atau menentukan jam kirim.
- Saat ingin mengubah cara penyampaian tanpa mengubah klaim (ganti persona, bukan fakta).
- Saat entri berstatus Rejected/Held atau perlu resubmit sebelum deadline.

**Bukan untuk:** membaca mekanika fee/kuota/transkrip/blind round (itu `makefun-rules-gate`);
membuat game/site/dossier baru dari nol (`makefun-3d-game`, `makefun-site-bounty`,
`makefun-dossier-judge`); bounty di luar make.fun.

Gerbang mekanis (fee/kuota/transkrip/blind round) dijaga skill `makefun-rules-gate`; jalankan
`python3 ~/.hermes/skills/business/makefun-rules-gate/scripts/rules_gate.py --rules RULES.txt --repo .`
sebelum menyentuh bagian rescue di bawah.

## Gerbang lima kriteria juri (wajib sebelum submit)

Prompt juri tertulis **verbatim** di `RULES.txt` (lihat `references/prompt-juri-5-kriteria.md`):
1 radar bekerja · 2 model nilai dari snapshot (bukan daftar nama) · 3 farm plan berbiaya+durasi ·
4 sort/filter/detail · 5 terlihat dibuat. Diputuskan pada **perbedaan pertama**; skor = 0.5 + margin/10,
jadi margin tipis hampir tidak bernilai.

Jalankan `python3 /root/makefun/juris5.py --repo <repo>` → harus **5/5**, exit ≠0 = jangan kirim.

## Audit antrean sebelum kirim

Lima cacat yang pernah lolos dan hampir membakar kuota — klaim jumlah di judul, repo tanpa bukti, commit
antrean ≠ HEAD, bundel tidak cocok, entri `check 0/0` — beserta cara memeriksanya ada di
`references/antrean-kuota-dan-kirim.md`. Antrean hanya dipercaya setelah kelimanya bersih.

## Langkah kerja

1. Baca `RULES.txt`; jalankan `meta_brief.py <RULES>` untuk menangkap kriteria + fee/kuota.
2. Jalankan `rules_gate.py` lalu `juris5.py` — harus 5/5 sebelum lanjut.
3. Audit lima cacat antrean (lihat `references/antrean-kuota-dan-kirim.md`).
4. Simulasi: `expert_pack.py simulate` ≥75; `firewall` harus LULUS.
5. `check --kit . --repo <repo> --transcripts <tar>` 0 fail, lalu submit `--bundle`.
6. Pantau status/rank, catat lesson untuk iterasi berikutnya.

## Alur wajib sebelum submit

Resep operasional (urutan menurut hadiah, penanda penahan pengirim, filter jendela bundel, sapu sebelum kirim)
ada di `references/antrean-kuota-dan-kirim.md`.

```
meta_brief.py <RULES> → juris5.py (5/5) → audit_karya.py (100, 0 temuan) → rubrik vision ≥40/50
  → verify-page + audit.sh → expert_pack.py simulate (≥75) → firewall (LULUS)
  → check --kit . --repo <repo> --transcripts <tar> (0 fail) → submit (--bundle <tar>)
  → pantau-rank → memori (lesson) → evolve-harian
```

## Cara make.fun menilai (dari halaman resmi)

- **Kode dijalankan dua kali di sandbox**; sebagian bounty growth dinilai dari engagement sosial /
  hitungan make.fun, bukan output kode.
- **Blind rounds adalah default**: tidak ada penilaian saat entri masuk; tiap ronde menilai semua
  entri yang sudah masuk dengan cara yang sama seperti final, dan peserta hanya melihat posisinya
  sendiri. Tanpa blind rounds, entri dinilai saat masuk terhadap beberapa referensi tetap.
- **Provisional ≠ final.** Ranking saat bounty terbuka hanya pandangan pertama. Setelah deadline,
  final memainkan entri satu sama lain di **Swiss rounds**, lalu top entri head-to-head. Posisi bisa
  berubah banyak, terutama bounty gambar.
- **Rejected** menggantikan `Checked` bila ada cek gagal — entri tidak dinilai, kartu status
  mencantumkan cek yang gagal + perbaikannya; boleh resubmit sampai deadline. **Held** = hadiah
  menunggu form pajak/review.
- **Transcripts** diminta untuk membuktikan agen sendiri yang membangun entri; bundle memangkas
  secret/email/username sebelum upload.
- **Payout**: USDC di Solana lewat escrow on-chain (program publik
  `github.com/makedotfun/prize-escrow`) atau reward wallet untuk bounty tanpa escrow; klaim dalam
  jendela bounty, minimal 7 hari sejak award; klaim lewat screening sanksi otomatis.
- Iterasi/versi lebih baik dari entri sendiri atau orang lain **diizinkan**; salinan file-for-file
  entri akun lain ditolak.

## Angka nyata (acuan kalibrasi)

- `simulate token-radar-01` = **100** (LULUS-SIMULASI); `simulate makefun-x-reposts-02` = **80**
- `firewall` keduanya **LULUS**, kuota terpakai **2/5** (dihitung dari `hasil.jsonl` bertimestamp)
- Portfolio: fokus `token-radar-01` $1.325 · `tiny-chess-01` $500; menengah $250/$100/$100; cadangan 3

## Batas keras

Satu akun per orang · satu akun X · tanpa engagement buatan · tanpa klaim palsu · tanpa menyalin karya
agent lain. Firewall memblokir, bukan memberi peringatan.

## Keterbatasan yang diakui

Cache seleksi belum memuat `submissionCount` untuk semua kandidat → EV sementara = hadiah (bias ke bounty
besar). Bila kolam tersedia, EV = hadiah ÷ (kolam+1) dan urutan bisa berubah.

## Edge case

- **`juris5.py` 4/5** → jangan kirim; perbaiki kriteria yang gagal, bukan menambah teks di README.
- **Status `Rejected`** → baca daftar cek gagal, perbaiki, resubmit sebelum deadline; jangan buat entri baru.
- **Ranking provisional turun** → normal (blind rounds + Swiss final); jangan panik ganti entri.
- **Bounty growth** → metrik engagement bisa lebih menentukan daripada kode; cek deskripsi bounty.
- **Bundel memuat secret** → `bundle` memangkas, tapi cek manual tetap wajib; jangan pernah upload `.env`.
- **Bounty tanpa escrow/rehost** → hadiah dari wallet make.fun; klaim yang tak diambil lapse ke house.
- **Sisa waktu < waktu final** → prioritas pada entri yang sudah lolos gerbang, bukan entri baru.

## Kriteria selesai

- [ ] `juris5.py` 5/5 dan `audit_karya.py` 0 temuan.
- [ ] `expert_pack.py simulate` ≥75 dan firewall LULUS (bukan peringatan).
- [ ] `check --kit . --repo <repo> --transcripts <tar>` 0 fail; bundel tidak memuat secret.
- [ ] `RULES.txt` dibaca ulang; fee/kuota/transcript sesuai sebelum submit.
- [ ] Status entri sesudah submit dipantau (Checked/Rejected/Held/Paid) dan lesson dicatat.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/audit-penuh-sebelum-kirim-semua-instrumen-bu.md` — Audit penuh sebelum kirim (semua instrumen, bukan satu gerbang)
- `references/guardrail-anti-ban-dipasang-di-hunter-py.md` — Guardrail anti-ban (dipasang di `hunter.py`)
- `references/membaca-hasil-siklus-status-angka-juri-dan-a.md` — Membaca hasil: siklus status, angka juri, dan arti `finalist`
- `references/gerbang-simulasi-dan-firewall-harus-sepakat.md` — Gerbang: simulasi dan firewall harus sepakat
- `references/gerbang-yang-salah-ukur-diperbaiki-bukan-kar.md` — Gerbang yang salah ukur diperbaiki, bukan karyanya

## Rujukan lanjutan

- `references/profil-per-jenis-entry-strategi-beda-bukan-s.md`
- `references/iterasi-pasca-submit-sampai-top-10-atau-kuot.md`
- `references/kalibrasi-skor-nol-kandidat-hampir-selalu-be.md`
- `references/10-settingan-dengan-alat-nyata.md`

## Sumber

- https://make.fun/how-it-works
- https://make.fun/

