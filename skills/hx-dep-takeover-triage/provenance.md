# Provenance

- source_url_verbatim: `https://github.com/sickn33/antigravity-awesome-skills/blob/main/skills/supply-chain-risk-auditor/SKILL.md`
- card_url_verbatim (situs direktori): `https://claudeskills.info/skills/supply-chain-risk-auditor`
- fetch_url: `https://raw.githubusercontent.com/sickn33/antigravity-awesome-skills/main/skills/supply-chain-risk-auditor/SKILL.md`
- retrieved_at: 2026-12-19T22:56:00Z
- snapshot: `/root/.hermes/staging/skillforge/evidence/B/src/supply-chain-risk-auditor.SKILL.md`
- sha256 sumber: `a0a87a92558a43fa91c04b53d959e27edbce617c4ae3ce4cb46fb259dc20d89c`
- lisensi sumber: MIT (dilaporkan API direktori `claudeskills.info` untuk kartu ini; berkas lisensi
  repo tidak diperiksa per-berkas)
- mode derivasi: M1 SKILL-DIRECT (prosedur diekstrak, bukan disalin)

## Yang diubah

- Sumber berbahasa Inggris dan berbasis `gh` CLI; di sini bahasa Indonesia dan tanpa `gh` (pakai
  `curl` + `requests`), karena `gh` tidak terpasang di host ini.
- Kriteria sumber berbentuk narasi (7 poin); di sini dijadikan bobot angka yang deterministik
  (25/20/15/15/10/10/5) plus ambang banding, sehingga bisa diulang dan dibandingkan.
- Ditambah yang tidak ada di sumber: skrip penilai, kontrol negatif paket hantu, peringatan bahwa
  skor bukan vonis, dan pemeriksaan `scripts`/`attestations` (jalur bajak `postinstall` dan provenance).
- "When NOT to use" sumber dipertahankan sebagai batas (`npm audit`/CVE bukan wilayah skill ini).

## Catatan kejujuran

- Bobot 25/20/15/... adalah pilihan kurasi, bukan angka baku industri; ambang banding 60/30 pun
  ditetapkan di sini. Sumber tidak memberi bobot apa pun.
- `maintainers` npm adalah daftar akun rilis, bukan hak push repo — sumber juga hanya menyebut
  "single maintainer" tanpa membedakan; perbedaan ini dicatat di bagian Jebakan.
- Uji pembeda memakai `event-stream` (insiden 2018) dan `express`; keduanya bukan target hidup,
  hanya bahan kalibrasi.
