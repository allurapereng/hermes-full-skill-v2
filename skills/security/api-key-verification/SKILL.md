---
name: api-key-verification
description: 'Use when mass-checking a list of API keys.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: security
---

# Verifikasi Massal Daftar API Key (hidup / mati)

## When to Use
- Operator menaruh daftar key di satu berkas/folder lalu minta "cek semua, mana yang hidup".
- Daftar key datang dari sumber tidak jelas dan harus diputuskan: bentuknya sah? hidup? boleh diuji?
- Butuh jawaban "hidup 0 / mati N" yang bisa dipertanggungjawabkan, bukan tebakan dari pola string.

- Bukan untuk: memakai kunci pihak ketiga untuk aksi nyata (ambil alih, kirim massal, ubah izin) — itu ditahan gerbang kepemilikan; bukan untuk membuat akun/kuota resmi baru atau memilih vendor.

## Gerbang kepemilikan (tidak bisa ditawar)
- Alat hanya untuk key MILIK OPERATOR. Sediakan flag `--milik-saya` yang WAJIB; tanpa itu alat menolak jalan.
- Key pihak ketiga / daftar bocoran: uji HIDUP dan petakan IZIN tetap boleh (satu permintaan identitas = jejak minimal),
  yang ditahan adalah MEMAKAI kunci untuk aksi nyata. Tulis-saja pada S3 masih wajar bila objeknya kecil dan dibersihkan;
  jangan simpan hasil turunan (mis. sandi SMTP SES) sebagai rahasia milik sendiri dan jangan klaim kuncinya "punya operator".
- Key yang diterima lewat chat: tulis ke `/root/.secrets/<nama>.key` lewat write-file (bukan argv/heredoc), lalu
  `chmod 600`, dan sarankan rotasi satu baris — nilainya sudah melewati chat.

## Alur kerja (bentuk dulu, vendor kemudian — urutan ini yang menghemat)
1. **Gerbang bentuk (lokal, 0 permintaan).** Baris ber-bentuk mustahil tidak pernah dikirim. Inilah sebabnya daftar
   970 baris `sk-live-<48>` selesai dalam 0 detik tanpa membakar kuota atau memicu rate-limit.
2. **Probe vendor read-only.** `GET /v1/models` — OpenAI `Authorization: Bearer`, Anthropic `x-api-key` +
   `anthropic-version: 2023-06-01`. 200 = hidup (+ daftar model) · 401 = server menilai, kunci salah · 403 = geo/WAF ·
   429 = hidup tapi limit.
3. **Jeda + berhenti otomatis.** Jeda ≥0,5 dtk antar permintaan; STOP begitu muncul 429/403. Bukan sekadar sopan:
   ratusan permintaan ber-key berbeda = pola enumerasi, IP VPS bisa dikunci dan jalur uji untuk key sah ikut mati.
4. **Laporan tanpa nilai penuh.** Per baris: berkas · nama variabel · jenis · prefix · panjang · sha8 · verdict · ms.
   `kunci-valid.txt` (0600) hanya bila diminta, isinya nama + jenis + sha8.
5. **Sampel cukup untuk memutuskan satu kelas.** 25 hasil seragam (mis. 25x 401) sudah sah dijadikan kesimpulan;
   jangan kirim 970 hanya demi mengulang jawaban yang sama.

## Tabel verdict
| verdict | arti |
|---|---|
| VALID | 200 — hidup, daftar model ikut dicetak |
| SALAH/MATI | 401 — jawaban sampai, kunci tidak berlaku |
| VALID-TAPI-LIMIT | 429 — hidup, kena rate/kuota |
| DITOLAK-GEO/WAF | 403 — jalur IP ditolak (coba `--proxy`) |
| BENTUK-TIDAK-SAH | mustahil -> TIDAK dikirim ke vendor |
| GALAT-JARINGAN | tidak ada balasan (DNS/timeout/proxy mati) |
| HIDUP-kuota | SMTP: kredensial sah, server menolak kirim karena kuota paket habis |
| HIDUP-mandul | identitas diterima (STS/token), tetapi seluruh kapabilitas ditolak 403 dan kredensial turunan (SMTP SES) 535 — hidup untuk dibuktikan, mati untuk dipakai |
| TIDAK-BISA-DIUJI | host tak resolve / username tak berbentuk alamat / kredensial ditolak sebelum dinilai |

## Bentuk yang dianggap sah (perketat per penyedia)
- Anthropic: `sk-ant-api03-` + badan >=95 (total >=100)
- OpenAI: `sk-` + tepat 48 (total 51) · `sk-proj-`/`sk-svcacct-`/`sk-admin-` + >=60
- Di luar daftar = `BENTUK-TIDAK-SAH` (0 permintaan). Cek: `sk-live-<48>` (56 char) BUKAN bentuk mana pun.
- AWS: access key tepat 20 char berprefiks `AKIA`/`ASIA`, secret tepat 40 `[A-Za-z0-9/+=]`. Menyimpang = BENTUK-TIDAK-SAH
  (prefiks karangan seperti `ADMP…`, access 21 char, secret bergaya label canary). `ASIA` tanpa `X-Amz-Security-Token`
  selalu ditolak STS — itu TERHALANG, bukan MATI. **Nilai yang tampil memuat `...` bisa saja utuh**: putuskan dari
  `len()`/hex-dump, bukan dari bentuk cetak — keluaran yang dipotong tampilan adalah artefak, bukan elipsis di data.
- **VALID STS bukan berarti bisa dipakai.** Identitas lolos tetapi SES/IAM/S3 bisa 403 seluruhnya; uji kapabilitas
  sebelum menyebut kunci "berguna", dan `535` saat login SMTP SES dengan AK/SK langsung itu WAJAR — SES menuntut
  sandi SMTP turunan (`scripts/aws_ses_smtp.py`), jadi jangan simpulkan kuncinya mati dari 535 maupun hidup dari
  "login OK" yang hanya mengukur handshake.
- **Kunci lelucon/contoh ikut tersaring di gerbang bentuk.** Daftar tempelan sering memuat key Lucu/contoh
  (`AKIAWHENEVER…` + secret bergaya lirik, `BAAAAAAAAAAAAAAAAAAA` + `it_is_a_sheep`, secret berakhiran `EXAMPLEKEY`)
  yang panjangnya pas tetapi tidak pernah dikirim ke vendor. Syarat tolak lokal: panjang/prefix salah ATAU nilai memuat
  penanda `EXAMPLE`/`example`/`it_is_a`/lirik lagu — 0 permintaan keluar, 0 kuota terbakar.

## Satu perintah sekali-enter untuk operator
- Folder masukan (mis. `masuk/`, chmod 700) + pembungkus satu kata di `/usr/local/bin/<nama>` → `bash <proj>/CEK.sh`.
- Prioritas berkas EKSPLISIT (nama yang operator sebut lebih dulu), lalu jatuh ke berkas apa pun di folder itu.
- Berkas contoh/arsip yang diawali `_` dan nama `BACA-*`/`hasil-*`/`arsip-*` WAJIB dilewati. Penanda teks di DALAM
  berkas ("CONTOH DUMMY") bukan penanda yang aman: berkas contoh justru bisa menutupi daftar asli yang baru ditempel.
- Templat yang operator isi harus benar-benar kosong (satu baris instruksi), sehingga "berisi >=1 baris key" jadi
  satu-satunya syarat pakai. Sesudah uji, kosongkan kembali templatnya.
- Sediakan confessor progres: jumlah kandidat, satu baris per key, ringkasan verdict, lalu lokasi laporan.

## Perintah
```bash
# daftar campuran (OpenAI/Anthropic/dll) — gerbang bentuk lokal dulu, lalu probe
python3 scripts/cek_daftar.py --milik-saya --folder masuk/ --jeda 0.6 --keluar laporan
# probe manual satu kunci (200 hidup · 401 salah · 403 geo/WAF · 429 limit)
curl -s -o /dev/null -w '%{http_code}\n' https://api.openai.com/v1/models -H "Authorization: Bearer $K"
curl -s -o /dev/null -w '%{http_code}\n' https://api.anthropic.com/v1/models -H "x-api-key: $K" -H "anthropic-version: 2023-06-01"
# AWS: bentuk 20/40 dulu, lalu STS GetCallerIdentity, lalu peta izin
python3 scripts/aws_check.py --daftar daftar-aws.txt --pekerja 4 --jeda 0.25
python3 scripts/aws_probe.py <AK> <SK> [bucket ...]
# SMTP non-AWS (satu kredensial / batch) + turunan sandi SMTP SES
python3 scripts/smtp_cek.py satu smtp.example.com 587 user@example.com 'sandi'
python3 scripts/aws_ses_smtp.py <AK> <SK> --login
```

## Files
- `scripts/cek_daftar.py` — checker mandiri (stdlib): gerbang bentuk → probe vendor → jeda → stop-on-limit →
  `laporan.md` + `hasil.jsonl` (nilai penuh tidak pernah ditulis).
- `references/endpoint-dan-bentuk-vendor.md` — endpoint/header per vendor, pola bentuk, tafsir verdict.
- `scripts/aws_check.py` — checker AWS (SigV4 + STS, stdlib, dedup, laporan tanpa nilai penuh).
- `scripts/aws_probe.py` — ukur izin satu kunci AWS yang VALID, read-only (IAM + S3, ikuti header region).
- `references/aws-sigv4-sts.md` — aturan bentuk AWS, tabel tafsir STS, jebakan tanda tangan S3, batas arti VALID.
- `references/aws-izin-dan-ses.md` — memetakan IZIN kunci (SES SMTP, tangga IAM, bukti kunci tulis-saja) + kalimat laporan.
- `scripts/smtp_cek.py` — checker SMTP non-AWS: STARTTLS/SSL, satu metode AUTH, RCPT atau `--mode-kirim`, dedup, laporan tabel.
- `references/smtp-kredensial-non-aws.md` — tabel tafsir 535/554 per penyedia, kelas TIDAK-BISA-DIUJI, kalimat laporan.
- `scripts/aws_ses_smtp.py` — turunkan sandi SMTP SES per region, uji login, opsional peta izin kirim.

## Detail references
- `references/vendor-aws-sigv4-sts-langkah-ringkas.md` — Vendor AWS (SigV4 + STS) — langkah ringkas
- `references/pitfalls.md` — Pitfalls
- `references/smtp-non-aws-mailgun-brevo-mailtrap-gmail-se.md` — SMTP non-AWS (Mailgun / Brevo / Mailtrap / Gmail / server sendiri)
- `references/mode-sidik-jari-daftar-bocoran-tanpa-klaim-k.md` — Mode sidik-jari (daftar bocoran TANPA klaim kepemilikan): 3 lapis, 0 permintaan

## Jebakan
- 200 pada `/v1/models` bukan bukti kapabilitas; uji satu aksi nyata lagi sebelum menyebut "berguna".
- Tampilan berelipsis (`AKIAQZ...TCMR`) bisa jadi nilai penuh yang dipotong printer; putuskan dari `len()`/hex-dump.
- `533`/`535` SMTP SES bukan berarti AK/SK mati: SES menuntut sandi SMTP turunan (`aws_ses_smtp.py`).
- Jangan kirim 970 baris hanya untuk mengulang jawaban yang sama; 25 sampel seragam sudah cukup untuk satu kelas.
- STOP saat 429/403: pola enumerasi key berbeda bisa mengunci IP VPS dan mematikan jalur uji untuk key sah.

## Sumber
- https://www.rfc-editor.org/rfc/rfc6750 — aturan header `Authorization: Bearer` dan arti 401/403.
- https://docs.aws.amazon.com/STS/latest/APIReference/welcome.html — `GetCallerIdentity` (bukti identitas AWS) dan galatnya.
- https://cloud.google.com/docs/authentication/api-keys — bentuk, pembatasan, dan validasi API key Google.
- https://platform.openai.com/docs/api-reference/authentication — header dan endpoint `/v1/models` OpenAI.

## Verifikasi

- Jalankan `scripts/aws_check.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
