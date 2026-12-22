---
name: hx-dep-takeover-triage
description: 'Use when menilai risiko takeover sebuah dependensi.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [supply-chain, npm, registry, maintainer, takeover, triage]
triggers: [nilai risiko takeover, maintainer tunggal, paket npm mencurigakan, audit dependensi]
dependencies: [python3, requests, curl, jq]
metadata:
  hermes:
    category: security
    tags: [supply-chain, npm, registry, maintainer, takeover, triage]
    related_skills: [hx-api-top10-audit, hx-dork-mesin-banyak]
---

# Triage risiko takeover dependensi (bukan skor kosong)

Dependensi dibajak lewat jalur yang sempit: satu akun maintainer, rilis yang tak diawasi, repo
terbengkalai. Skill ini mengubah fakta publik yang bisa diperiksa (jumlah maintainer, umur rilis,
status arsip repo, ada/tidak SECURITY.md, unduhan) menjadi skor 0-100 berbanding, plus alasan yang
bisa dibantah. Skor **bukan** vonis: ia hanya memilih paket mana yang perlu dibaca manual lebih dulu.

Hanya baca (read-only) ke `registry.npmjs.org` dan `api.github.com`; tidak memasang paket, tidak
mengeksekusi `postinstall`. Rate limit GitHub tanpa token 60/jam — pakai token di env bila ada.

## When to use

- Sebelum audit: memilih 10-20 dependensi paling rawan dari ratusan, bukan menebak.
- Menilai satu paket yang mau dipakai (atau baru masuk lewat PR).
- Menyusun bagian "supply chain" di laporan: butuh angka yang bisa direproduksi.

Bukan untuk: `npm audit`/CVE (itu kerentanan, ini risiko takeover), atau lisensi.

## Prasyarat

- Python 3 + `requests`, jaringan keluar ke registry npm dan GitHub.
- Token GitHub opsional di `GH_TOKEN` (tanpa token tetap jalan, lebih lambat kena limit).
- Skrip penilai dari skill ini: `references/skor-dep.py` (salin ke `~/labs/dep/skor_dep.py`).

## Prosedur

1. Kumpulkan daftar paket dari manifest target, jangan dari ingatan:
```bash
python3 - <<'EOF'
import json,glob,re
pk=set()
for f in glob.glob('**/package.json', recursive=True):
    d=json.load(open(f))
    for k in ('dependencies','devDependencies','peerDependencies'):
        pk|=set((d.get(k) or {}).keys())
print('\n'.join(sorted(pk)))
EOF
```
2. Jalankan penilai pada seluruh daftar (satu proses, urut skor):
```bash
mkdir -p ~/labs/dep && cd ~/labs/dep
cp /root/.hermes/skills/hx-dep-takeover-triage/references/skor-dep.py .
python3 skor_dep.py $(tr '\n' ' ' < daftar.txt) | tee hasil.jsonl
```
3. Ambil 5 teratas berbanding `TINGGI`; periksa manual tiap alasan — buka registry mentah dan repo:
```bash
curl -s https://registry.npmjs.org/<paket> | python3 -c "import json,sys;d=json.load(sys.stdin);print([m['name'] for m in d.get('maintainers',[])], d['time']['modified'])"
```
4. Cek jalur bajak yang paling sering: `postinstall`/`install` di `scripts`, dan rilis 2 terakhir
   versus commit repo (paket yang rilisnya tidak berasal dari repo resmi = merah):
```bash
curl -s https://registry.npmjs.org/<paket> | python3 -c "import json,sys;d=json.load(sys.stdin);v=d['dist-tags']['latest'];print(d['versions'][v].get('scripts'), d['versions'][v].get('dist',{}).get('attestations'))"
```
5. Cari provenance/attestation (rilis dari CI resmi): bila `attestations` kosong pada paket populer,
   catat sebagai temuan konteks, bukan otomatis tinggi.
6. Rekap: tabel `paket · skor · banding · alasan teratas`, lalu putuskan (pertahankan / ganti / audit
   mendalam). Jangan menyebut paket "terkompromi" hanya dari skor.

## Kriteria bukti

- Ada keluaran JSON per paket dengan `skor`, `banding`, dan minimal satu `alasan` yang bisa dibuka
  ulang di registry/GitHub.
- Setiap paket `TINGGI` punya minimal dua alasan independen (mis. maintainer tunggal **dan** arsip).
- Ada kontrol negatif: paket tak dikenal menghasilkan `skor: null, banding: TIDAK-ADA`, bukan 0.
- Kesimpulan menyebut paket mana yang **dipertahankan** meski skornya tidak nol, dengan alasan.

## Jebakan

- Skor tinggi ≠ terkompromi: `zod` dapat 25 karena satu maintainer, padahal aktif dan diaudit.
- Paket populer justru bisa `RENDAH` walau tanpa SECURITY.md (`express` 10) — popularitas menutupi
  kelemahan proses; sebut apa adanya.
- `_npmUser` per versi menunjukkan akun yang menerbitkan rilis terakhir; `maintainers` hanya daftar akun npm, bukan hak push repo; cek juga `collaborators` repo
  bila perlu.
- Repo arsip tapi paket masih diunduh jutaan kali = kandidat paling berbahaya (fork/bajak akun).
- Tanpa token GitHub, 60 request/jam habis setelah ~15 paket; batch dan jeda.
- Jangan skor paket privat/git URL sebelum memastikan registry-nya (404 = `TIDAK-ADA`, bukan palsu).

## Verifikasi

- Ulangi langkah 2 pada 3 paket yang sama; skor harus identik (waktu rilis berubah harian, jadi
  catat tanggal pengambilan).
- Kontrol negatif: `python3 skor_dep.py paket-hantu-tidak-ada-xyz` → `{"skor": null, "banding": "TIDAK-ADA"}`.
- Kontrol pembeda: `event-stream` (dibajak 2018, arsip) harus `TINGGI`; `express` harus `RENDAH`.
- Cocokkan satu alasan dengan sumber mentah: `curl -s https://registry.npmjs.org/event-stream`
  → `maintainers` berisi satu akun, `time.modified` 2022.

## Rujukan

- `references/skor-dep.py` — penilai 0-100, alasan, banding.
- `references/registry-publik.md` — endpoint yang dipakai + arti tiap field.
- `references/dorks.md` — perintah siap pakai (≤25 baris).
- `verification.md` — keluaran asli.
- `provenance.md` — URL verbatim, sha256, lisensi, perubahan.

## Sumber diperiksa

- `https://raw.githubusercontent.com/npm/registry/main/docs/REGISTRY-API.md` — packument memuat `maintainers`, `_npmUser` per versi, `time.created/modified`, `dist-tags`; search API punya qualifier `maintainer:` (dibuka 2026-12-21).
- `https://snyk.io/blog/a-forgotten-contributor-account-compromised-the-entire-mastra-npm-package-scope` — scope `@mastra` dibajak 17 Jun 2026 lewat akun kontributor lama yang akses scope-nya tidak dicabut; 143 paket direpublish, `@mastra/core` ~4 juta unduhan/bulan (dibuka 2026-12-21).
