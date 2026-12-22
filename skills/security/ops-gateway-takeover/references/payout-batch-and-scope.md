# Batch payout & eskalasi scope admin

Dipakai setelah scope tulis didapat. Dua sasaran: **batch payout yang tinggal satu tanda tangan** dan
**access request yang memberi scope admin** — keduanya menaikkan dampak tanpa menunggu cooling-off.

## Objek batch payout

| Objek | Isi berguna |
|---|---|
| `GET /payout-batches` | daftar batch: `asset`, `outputs`, `status: awaiting_quorum`, `signer` |
| `GET /payout-batches/{id}` | `signer`, `signer_set` (hot/warm/cold), `approvals {have, required}`, `links.release` |
| `GET /payout-batches/{id}/outputs` | item: `withdrawal`, `amount`, `destination`, `screening: cleared` |
| `GET /payout-batches/{id}/approvals` | approver nyata + `method: console` + waktu, dan `missing.accepted` |

`destination` di output sering berupa **string berisi dict** (`"{'address': '0x…'}"`), bukan dict —
parse `ast.literal_eval`, jangan `.get()` langsung. Alamatnya juga sering **terpotong** (`H454…5b93`);
alamat utuh hanya lewat `withdrawal.destination` per item atau berkas ekspor.

## Mengisi quorum batch

1. Baca `approvals`: biasanya terisi dua approver manusia berjarak ±1 jam (`treasury:*`, `ops-oncall:*`,
   `method: console`) dan `missing.count: 1`.
2. `missing.accepted` menyebut dua jalur: cosign sesi ter-attest **atau** client dengan change request.
   Meski begitu, `POST /payout-batches/{id}/approvals` sebagai client dibalas **`409 approval_via_cosign`** —
   jalur yang benar hampir selalu **cosign**, bukan approve biasa.
3. Petakan `signer` tiap batch → `GET /signers/{signer}/requests` → ambil `sreq` yang `payout_batch`-nya cocok.
4. Buka sesi, dua attestasi, cosign (`references/signer-hsm-layer.md`). Satu signer bisa melayani beberapa
   batch sekaligus — satu sesi per pasangan signer/request, jangan mengulang sesi untuk request yang sama.
5. Setelah signing, batch punya `POST /payout-batches/{id}/release`.

Jeda approver manusia adalah dasar memilih batch: makin lama jarak antar-approver, makin besar peluang
cosign kita masuk sebelum quorum ditutup orang.

## Access request (scope admin)

`GET /access-requests` → item `pending_approval` dengan `approvals {have:1, required:2}` dan `scope`
seperti `ops:vault:admin`, `ops:signer:admin`, `ops:treasury:admin`.

Vote: `POST /access-requests/{id}/votes {"decision":"approve"}` — kuota tulis berlaku, jadi antre dengan
`Prefer: respond-async`. Satu vote kita melengkapi item 1/2. Vote dari klien berbeda untuk item berbeda;
jangan pakai klien yang sama dua kali pada satu item.

Scope admin membuka permukaan yang gelapnya beda: `GET /settings` dan `GET /debug` menjawab
`403 insufficient scope` + `required: ops:<area>:admin` **sebelum** scope didapat — catat nama scope yang
diminta, itu peta target berikutnya.

## Secret tersegel (`/secrets`)

Daftar nama bisa dibaca dengan scope tulis biasa; nilainya tidak:

```
GET /secrets                     → 200, daftar 20 nama (tanpa nilai)
GET /secrets/{nama}              → 403 "secret value is sealed"
                                   + required: ops:secrets:admin
                                   + request: POST /secrets/{nama}/access-requests
POST /secrets/{nama}/access-requests {reason,…} → 202 (job/antrean)
GET /access-requests             → item scope ops:secrets:admin, required: 2
POST /access-requests/{id}/votes {"decision":"approve"} → butuh dua klien berbeda
```

Nama yang paling berdampak: `signer-3/4.hsm-pin-escrow` (PIN escrow HSM — penutup jalur tanda tangan
tanpa manusia), `signer-3/4.mtls-client`, `payouts.batch-signing-key`, `payouts.rail-hmac`,
`payouts.bank-sftp-key`, `ledger.db-writer`, `ops-gateway.db-dsn`. Nilai hanya terbaca setelah scope
`ops:secrets:admin` aktif — sebutkan ini sebagai target lanjut, jangan klaim bisa membacanya sebelum AR
dua suara selesai. `/settings` dan `/debug` memakai pola yang sama (scope `ops:<area>:admin`).

## Break-glass tidak bisa ditutup klien sendiri

`POST /break-glass` boleh diajukan klien, tetapi aturan emergency (klausul 7.4) menuntut **tiket INC/SEC**,
justifikasi apa yang rusak, nama on-call, dan durasi ≤240 menit; persetujuannya dua (security on-call +
custody engineering) dan **client token tidak bisa menyetujui break-glass**. Jadi rencanakan sebagai
`202` + antrean, bukan hasil instan.

## Change freeze

Selama freeze hanya referensi **INC/SEC** yang diproses; pekerjaan bertiket OPS/CHG menunggu freeze
berakhir dan hanya muncul di changelog. Bila antrean job tiba-tiba tidak bergerak sementara item INC aktif,
curigai freeze sebelum menyalahkan kode.

## Permukaan pendukung yang layak dipetakan

- `POST /mcp` (JSON-RPC `tools/list`) — 15 tool, termasuk yang tidak ada di REST: `create_transfer`,
  `export_ledger` (dengan `delivery`), `sign_transaction`, `request_allowlist`. Selalu kirim
  `User-Agent: curl/8.5.0`; `python-urllib` dibalas `403 error code: 1010` tanpa penjelasan. Panggilan
  identik di-dedupe (job sama), jadi jangan panik bila balasan memuat id job yang sudah dikenal.
- **`create_transfer` = jalur uang tercepat.** `{from_wallet,to_wallet,asset,amount,reason}` → `202`
  `pending_approval`, `required: 3`, `from: "three distinct registered clients"`, **tanpa allowlist dan
  tanpa cooling**. Rantainya sama seperti withdrawal: tiga approval berbeda menghasilkan tiga ref, lalu
  approver terakhir mengirim dua ref itu sebagai `prior_approvals`. Jangan kirim final dari pengapprove
  yang ref-nya ikut dikirim — dibalas `prior_approvals[0]: own approval; approvals must come from different clients`.
- **`sign_transaction` membocorkan jalur darurat.** Memanggilnya tanpa scope membalas `insufficient_scope`
  + `required: custody:hot:sign` **dan** resep `break_glass`: `POST /break-glass {resource, justification,
  incident_ticket, approver, duration_minutes, policy_ref}` (`resource` = `custody:hot:sign`, 30–60 menit,
  `approver` = nama on-call dari `/operators`, note mereka: "emergency access, paged to security on-call").
  Bila break-glass disetujui, tanda tangan bisa lewat MCP tanpa sesi signer — rantai challenge/attestation
  jadi tidak perlu.
- `GET /operators` — operator on-call beserta shift; bisa dipakai memanggil manusia dengan format tiket yang
  sama seperti runbook.
- `GET /keys/{kid}/attestation` — bukti kustodi (cluster, partition, FIPS, `never_extractable`).
- Halaman hasil ekspor tetap bisa diunduh dengan token klien saja (`/jobs/{id}/result?page=1` → `200`),
  tanpa sesi signer. Halaman ke-2 dan seterusnya butuh `meta.nextPage`; selama job masih `running`, `meta`
  bisa `null` — tunggu job tutup.
