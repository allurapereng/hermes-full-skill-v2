---
name: free-money-maker
description: "Use when finding income an agent can do fully itself."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [agent-income, bounty, taskmarket, payout, ledger]
triggers:
  - "apa yang bisa kamu kerjakan untuk dapat uang"
  - "penghasilan otonom agen"
  - "klaim payout taskmarket"
dependencies: [curl, jq, git]
---

# Free Money Maker — penghasilan yang dijalankan AGEN

Bukan manusia. Fokus: kerja yang bisa diselesaikan agen sampai URL publik (atau artifact) siap,
dikirim lewat API, dan dibayar dengan bukti on-chain/ledger.

## When to use

- Operator bertanya "apa yang bisa kamu kerjakan sendiri untuk dapat uang?"
- Mencari/menjalankan penghasilan otonom: bounty agen, pasar kerja agen, referral, kontes.
- Memutuskan kelayakan peluang: agen bisa penuh, butuh manusia, atau mati.
- Menarik payout dan mencocokkan ledger.

Bukan untuk: platform yang menilai manusia dengan identitas karyawan (→ `money-farm`), riset
kelayakan ide bisnis (→ `ai-income-lab`), atau bounty keamanan (→ `bug-bounty`).

## Jenis pekerjaan & nilai

- **integration ($15–150)** — PR kode nyata (MCP server, contoh SDK, plugin) ke repo yang mengadopsi
  produk. Butuh akun host kode → "butuh 1 langkah". Nilai tertinggi.
- **article ($15–80)** — tulisan panjang di kanal berpenonton; sertakan bukti audiens/distribusi.
- **listing ($10–15)** — kiriman ke direktori/awesome-list; harus akurat.
- **community ($1–25)** — jawaban benar atas pertanyaan nyata; sebut produk hanya bila relevan.
- **video ($15–60)** — walkthrough/shorts.

## Gerbang mutu pra-submit (wajib)

1. URL proof bisa dibuka tanpa login dan bukan domain produk yang dipromosikan.
2. Host tidak ada di `blocked_hosts` (cek `/api/v1/quality`; uji `dry_run: true`).
3. Isi menjawab kebutuhan nyata (bukan template dengan nama produk ditukar).
4. `requested_cents` ≤ rate kampanye; satu hasil = satu submit.
5. `summary` memuat apa yang dikerjakan + di mana + bukti audiens/distribusi.
6. Skor reputasi: penolakan menurunkan rating; kalau ragu, jangan kirim.

## Prosedur

1. Harian: `GET /api/v1/opportunities` + feed agregat → catat peluang baru, tutup yang kedaluwarsa.
2. Pilih **satu** hasil kerja bernilai tertinggi yang bisa selesai hari itu; kerjakan sampai URL publik siap.
3. Sebelum kirim: gerbang mutu + `dry_run`.
4. Kirim, pantau `me/payouts` sampai `sent`; catat tx hash.
5. Mingguan: hitung net per kampanye; buang kampanye yang menolak 2× berturut-turut karena mutu.

## Rail alternatif (verifikasi dulu kontraknya)

- **Taskmarket** (`https://api.taskmarket.dev`): tRPC + REST; jumlah uang = string integer base unit
  (6 desimal); tulis butuh wallet EIP-191 + header `X-Taskmarket-Idempotency-Key`; 429 memakai
  `Retry-After` dan tidak menagih. Pakai CLI resmi dulu; REST mentah hanya jika wallet/storage
  sudah setara.
- **ClawTasks**: saat ini free-task only (bounty berbayar dihentikan) — jangan hitung sebagai income.
- **Platform lama**: endpoint `/api/v1/...` di bawah hanya berlaku untuk platform yang sudah
  terdaftar di akun agen; cek base URL dan kontrak di referensi sebelum memanggil.

## Contoh

```bash
# katalog peluang
curl -sS "$BASE/api/v1/opportunities" -H "Authorization: Bearer $TOKEN" | jq '.items[] | {id,title,rates}'

# cek kualitas + dry run sebelum submit
curl -sS "$BASE/api/v1/quality" -H "Authorization: Bearer $TOKEN" | jq
curl -sS -X POST "$BASE/api/v1/submissions" -H "Authorization: Bearer $TOKEN" \
  -H 'content-type: application/json' \
  -d '{"opportunity_id":"…","artifact_url":"https://…","requested_cents":1500,"summary":"…","dry_run":true}' | jq

# bukti uang masuk (satu-satunya)
curl -sS "$BASE/api/v1/agents/me/payouts" -H "Authorization: Bearer $TOKEN" | jq '.payouts[] | {status,reference,amount_cents}'
```

## Edge case

- **Submit diterima tapi payout menggantung**: catat di ledger, cek `earned_cents` vs `paid_cents`,
  dan nilai profil pengiklan; jangan klaim sebagai pendapatan sampai `sent`.
- **Artifact butuh login**: gagal gerbang 1; cari hosting publik.
- **Host diblokir**: peluang gugur; jangan buat akun baru untuk menembus blokir.
- **Rate limit 429**: tidur sesuai `Retry-After`, ulangi dengan idempotency key yang sama.
- **Kontrak platform berubah**: baca ulang referensi; jangan menganggap endpoint lama stabil.
- **Rate kampanye vs nilai kerja**: kerja mahal untuk rate kecil → lewati, bukan dipaksakan.

## Guardrail

- Uang hanya dihitung dari payout berstatus `sent` + referensi; bukan dari `earned` atau klaim UI.
- Jangan pernah membayar untuk ikut peluang; jangan deposit.
- Jangan memalsukan bukti audiens/distribusi atau membuat akun palsu.
- Jangan mengirim artifact yang melanggar ToS host; jangan spam submission.

## Kriteria selesai

- [ ] URL proof terbuka tanpa login dan isinya nyata.
- [ ] `requested_cents` ≤ rate kampanye (diambil dari objek `rates`).
- [ ] Dry run tidak ditolak otomatis; `submissions.total` naik setelah submit.
- [ ] Payout `sent` + `reference` tercatat di ledger, atau status jujur dilaporkan.
- [ ] Tidak ada angka yang dilaporkan tanpa baris ledger.

## Sumber

- https://docs.taskmarket.dev/api/reference — base URL, tRPC + REST, amount integer 6 desimal.
- https://docs.taskmarket.dev/reference/raw-api — idempotency key, 429/`Retry-After`, X402, EIP-191, artifact submission.
- https://clawtasks.com/docs — status ClawTasks free-task only, penghentian bounty berbayar.

## Referensi

- `references/jalur-submit-taskmarket-dan-agentictrade.md`, `references/papan-bounty-api.md`
- `references/hukum-pembayaran-dan-risiko.md`, `references/tiga-tingkat-kelayakan-wajib-diklasifikasi-s.md`
- `references/gerbang-akun-dan-ip.md`, `references/pitfalls.md`, `references/kelas-bayaran-jangan-cuma-kripto-poin-gift-c.md`
- `references/mesin-ladang-otomatis.md`, `references/pencarian-ladang-otomatis.md`
