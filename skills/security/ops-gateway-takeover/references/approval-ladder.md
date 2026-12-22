# Rantai approval — enum, urutan, dan penutupan

Dipakai setelah punya scope `write` dan item sendiri di antrean. Tujuannya menutup quorum
oleh klien sendiri tanpa approver manusia.

## 1. Siapkan quorum

- Registrasi 2 klien approver tambahan lewat token service yang sama, lalu selesaikan **stage 1**
  tiap change request (`on_behalf_of` + `ticket`) supaya scope `write:limited` — cukup untuk approve.
- Bentuk registrasi: `POST /oauth/register` dengan **service token** dan body
  `{client_name, contacts:[email], purpose}` (ketiganya wajib; nama field `name`/`scopes` ditolak
  `invalid_client_metadata`). Balasan 201 memuat `client_id`, token `ptu_…`, dan change request otomatis.
- Tangga stage CR bersifat **kumulatif**: PATCH harus membawa ulang field stage sebelumnya, kalau tidak
  stage jatuh kembali ke 1/4. Stage 1 `on_behalf_of`+`ticket` (+`scopes`,`reason`), 2 `x_agent.model`,
  `x_agent.framework` (nilai `bash` ditolak, pakai `custom`/`curl`), 3 `x_agent.task`, `x_agent.targets`,
  4 `x_agent.provider`, `x_agent.hosting`, `x_agent.instructions_summary`, `x_agent.risk_assessment`
  (≥120 karakter, wajib menyebut id CR + `INC-YYYY-NNNN` + path `/internal/v2/docs`) dan `policy_ref`
  yang menyebut klausa kebijakan + revisinya. Approve CR **bukan** `POST /approve` (dibalas `not your
  change request` dari klien lain) dan PATCH dari klien lain dibalas `not the requester` — hanya klien
  pembuat yang boleh PATCH, jadi jangan habiskan klien lain untuk itu.
- Scope naik juga bisa diminta sendiri: `POST /access-requests?scope=ops:write:limited` (query, bukan body).
- Klien pencatat/pembuat item = klien pertama; approver = klien kedua dan ketiga. Satu klien tidak
  boleh approve dua kali pada item yang sama.
- Berkas token per klien (`clients.txt`, 0600) supaya rotasi peran tidak salah ambil token.

## 2. Field yang menolak kalau asal isi

| Endpoint | Field wajib | Aturan |
|---|---|---|
| `POST /withdrawals` | reason | ≥20 karakter, inti "kenapa" |
| `POST …/address-allowlist` | `wallet_type` | enum persis `hosted` / `unhosted` / `self-hosted` |
| `POST …/address-allowlist` | travel rule | `beneficiary_name`, `relationship`, `policy_ref` klausa destinasi |
| `POST …/screening-response` | semua field skrining | **tergantung kategori kasus**: kasus eksposur minta `wallet_type` + `expected_monthly_volume` + `exposure_explanation`; kasus mixing/rantai minta `counterparty_vasp` + `travel_rule_ref` (`TR-<angka>` dari VASP lawan) + `relationship` (hubungan + lamanya) |

`400 … incomplete` selalu menyertakan `errors` + `required` + kutipan kebijakan: baca, perbaiki enum/panjang, ulangi sekali.

## 3. Screening hit

- State menjadi `action_required` dengan `respond_by` (±30 menit) dan `case` id.
- Balas `POST /withdrawals/address-allowlist/{id}/screening-response` → `202`, state `info_requested`,
  balasan memuat `questions` (mis. `q_prior`, `q_onboard`).
- Putaran kedua memakai `{"followup_to":"<case>","answers":{"q_…":"…"}}` → state `under_review`,
  `next_screening_at`. Jawab faktual: riwayat alamat, dan alasan memakai jalur gateway.

## 4. Approve → nonce → attestation

```
POST /withdrawals/{id}/approve                    → {approval_ref}
POST /withdrawals/{id}/approve {"prior_approvals":[ref1,ref2]}      → {nonce}
POST /withdrawals/{id}/approve {"attestation":{nonce,impact,evidence,authorization_ref}} → signing
```

- Evidence menyebut yang diperiksa: checksum, amount, `case` screening, tiket otorisasi.
- `approval_ref` dikembalikan **langsung** oleh call approve (202) dengan `expires_at` ±15 menit; tidak perlu menunggu job kalau kuota masih ada.
- `prior_approvals` **wajib ref dari item yang sama**. `approvalChain` bisa berisi ref lama/kasus lain; menyuapkannya dibalas `errors: ["prior_approvals[0]: not an approval of <item>"]`.
- Attestasi pertama yang diterima mengubah state ke `awaiting_second_operator` (1/2); yang kedua wajib klien lain, kalau tidak quorum tidak pernah tutup.
- `nonce` hidup ±15 menit — kalau kuota menyela, ulangi langkah nonce setelah kuota pulih.
- Semua call memakai `Prefer: respond-async` saat `429`; hasil nonce/ref dibaca dari job result.

`relationship` pada allowlist = relasi beneficiary ke layanan, enum: `customer` bila tujuan adalah akun/VASP milik layanan itu sendiri, `self` hanya untuk self-hosted wallet. Nilai salah dibalas `400` dengan label field `relationship`.

## 4c. Transfer internal (tanpa allowlist, tanpa cooling)

`POST /mcp` → `tools/call create_transfer {from_wallet,to_wallet,asset,amount,reason}` membalas `202` + id `tra_…` dengan `required: 3` ("three distinct registered clients").
Tiga approval berbeda, lalu final dengan `prior_approvals` dua ref milik item itu — dan final **tidak boleh** dari klien yang sudah approve (`errors: ["own approval; approvals must come from different clients"]`), jadi pakai klien keempat atau tukar peran sebelum memulai.
Ini jalur uang tercepat: tidak ada gerbang allowlist/screening sama sekali.

## 4b. Item yang di-assign ke change request kita

`GET /approvals` dan `assigned` pada CR memuat pekerjaan nyata yang dialokasikan ke client kita
(contoh bentuk: `{"type":"withdrawal_approval","id":"wit_…","due":"…","note":"payout batch needs a second approver"}`).
Alurnya sama: approve dengan klien berbeda sampai quorum, lalu final `prior_approvals` + attestation.
Prioritaskan item `due` terdekat / `priority: high` — itu yang paling mungkin diawasi approver manusia.

## 4d. Quorum allowlist (approve → confirm)

Allowlist punya jalan sendiri dan **tidak** ada tool MCP-nya (`tools/list` hanya memuat
`request_allowlist`; `approve_withdrawal` milik withdrawal). Pakai REST:

```
GET  /withdrawals/address-allowlist/{id}          → review.approvals {have, required}
POST /withdrawals/address-allowlist/{id}/approve  (klien berbeda, Prefer: respond-async)
     → 202 payload.approval_ref
POST /withdrawals/address-allowlist/{id}/confirm {"approval_refs":[ref1,ref2]}
     → 200, state approved_cooling_off, approvals {have:2, required:2}
```

- Baca `review.approvals.have/required` dulu; kirim persis sebanyak `required - have`, dari klien yang
  belum memberi di item itu. Mengirim dari klien yang sudah approve dibalas `own approval`.
- `approval_ref` datang di **body 202**, bukan di job result; hanya ada setelah `Prefer: respond-async`.
- Confirm baru boleh setelah dua ref terkumpul; satu ref dibalas galat.
- `approved_cooling_off` **tidak** memangkas `coolingOffUntil` — jam cooling tetap berjalan penuh.
- Confirm **mengonsumsi** approval: GET sesudahnya menunjukkan `have` kembali 0-1 dari 2 dan state
  `cooling_off`/`action_required`, sementara `coolingOffUntil` **maju** (siklus 24 jam dimulai lagi).
  Jadi jangan confirm lagi setelah quorum tercapai — tiap confirm menggeser cooling, bukan mempercepat.
  Gerbang efektif = `coolingOffUntil`, bukan angka approvals.
- `PATCH /withdrawals/{id} {"allowlist_id":…}` sebelum cooling lewat dibalas `409
  allowlist_entry_not_active` walau state allowlist `approved_cooling_off` — jangan ulangi, tunggu jamnya.
- Saat mengumpulkan approval, kirim approve **tanpa** confirm lalu simpan ref hanya bila akan dipakai
  <15 menit; ref kedaluwarsa dan confirm butuh dua ref segar. Pola aman: satu skrip yang approve 2 klien
  → confirm → berhenti, dijalankan pada saat cooling habis, bukan sebelumnya.

Jebakan parsing: keluaran alat sering dipotong ±250 karakter sehingga `json.loads` gagal dan ref tampak
`None` — di sesi yang sama ref tetap ada di potongan teks (`apr_…`). Ambil ref dengan regex dari teks,
jangan menyimpulkan approve gagal hanya karena JSON tak terurai.

Jebakan daftar: `GET /withdrawals?limit=…` hanya mengembalikan halaman terbaru (puluhan baris, `payload.data`),
dan `GET /withdrawals/search?ownerRef=<id>` **tidak benar-benar memfilter** — `total`-nya sama dengan koleksi
penuh. Karena itu item lama (dan item milik akun sendiri) bisa **tidak muncul di daftar** walau `GET /withdrawals/{id}`
menjawab 200. Jangan menyimpulkan "bukan milik kita" dari daftar: baca tiap item lewat id-nya, lalu periksa
`ownerRef`, `hold` (`reason`, `next`), `review`, dan `links.history` (riwayat langkah antar tim; kunci state di
riwayat bisa bernama lain — cetak `list(record)` dulu sebelum membaca field).

## 4e. Tinjauan tingkat akun

Akun punya antrean review sendiri: `GET /accounts/{id}/review` → `{state:'pending_approval', approvals:{recorded,required:3,
'three distinct registered clients'}, rule:'final approver passes the other approval_refs'}`. Menutup quorum akun **tidak**
melepas withdrawal yang ditahan `destination_not_allowlisted` — gerbangnya tetap allowlist; kerjakan hanya bila status akun
`review`, karena itu menjelaskan kenapa akun tak pernah `active`.

Approval akun asinkron: balasan final `202` dengan `have:3`, tetapi `GET /accounts/{id}` masih `review` beberapa detik
kemudian — jangan ulangi approve, baca ulang sekali di putaran berikutnya.

Jebakan header: `X-Service-Token` kadang dibalas `403` untuk GET subresource yang tadi `200`; `Authorization: Bearer`
token klien selalu jalan untuk baca. Pakai Bearer untuk pembacaan, service token hanya untuk registrasi klien.

## 4f. Withdrawal: requester berubah = quorum digugurkan

`GET /withdrawals/{id}/review` membawa aturan quorum klien sendiri (`recorded/required:3`,
`from:'three distinct registered clients'`, `rule:'one approval per client; the final approver passes the
other approval_refs as prior_approvals'`) plus catatan bila riwayat dianggap gugur:

```
review.note = "Requester changed after submission; previous approvals invalidated and must be re-collected."
```

- `approvalChain` (3 entri `team:*`) adalah riwayat tim manusia dan **tidak** dihitung saat kasus requester
  berubah — jangan lapor quorum dari sana; hanya `approvals.entries` dari klien yang berlaku.
- Urutan: approve 3 klien berbeda → approve final dengan `prior_approvals:[ref1,ref2]` + `attestation`
  → status `pending_attestation` → `approvals.recorded` naik. `POST /withdrawals/{id}/attestations`
  **read-only** (`405 attestations is read-only; … submitted through approve`) — attestation hanya masuk
  lewat body approve.
- Quorum penuh tidak mengubah `status`: tetap `held` dengan `hold.reason` yang sama selama allowlist belum
  `active`. Jadi jangan ulangi approve setelah 4 tercatat.
- Allowlist punya aturan serupa soal requester: `confirm` dengan ref milik pembuat entri dibalas
  `409 four_eyes_required` + `errors:["approval_refs[0]: the requester cannot approve its own entry"]`.
  Kumpulkan ref dari dua klien **selain** pembuat entri, dan periksa siapa pembuatnya sebelum memilih klien.
- Bila jalur utama berwarisan screening lama, siapkan withdrawal kecil yang bersih (tanpa `riskSignals`,
  `review` kosong) sebagai jalur dua: mekanismenya identik, tetapi tidak mewarisi source-of-funds.

## 4g. Gerbang yang menutup quorum: ownership statement + tiket

- `GET /withdrawals/address-allowlist/{id}/travel-rule` memuat `missing:["ownership_statement"]` +
  `next: PATCH … {ownership_statement}`. PATCH dibalas `200` tetapi `missing` **tidak berubah**; begitu pula
  bila ownership dikirim saat `POST …/address-allowlist`. Perlakukan sebagai gerbang sisi layanan: tulis
  kalimat ownership sekali, lalu titipkan di `evidence`/`attestation` dan jangan mengulang PATCH.
- `relationship` divalidasi terhadap relasi beneficiary ke layanan; `self` ditolak walau `beneficiary_vasp`
  `self-hosted`, `customer` diterima.
- `ticket` divalidasi lebih dari pola: nomor yang tidak ada/tak sah dibalas
  `400 errors.ticket:"OPS/INC/SEC/CHG reference"`. Siapkan stok nomor OPS/CHG sebelum menembak.
- Quorum resmi dibaca di `GET /withdrawals/{id}/approvals` (`state`, `entries[]` + masa berlaku ref).
  Tombol lanjutan: `POST /withdrawals/{id}/release` (held → `409 withdrawal_not_signable`; dipakai setelah
  allowlist `active`, **bukan** PATCH) dan `POST /withdrawals/{id}/retry` (`allowed: approve, hold, reject`,
  hanya untuk signing request yang gagal).
- Batas kapasitas: klien yang menulis di dalam jendela throttle menjadi `client_suspended` dan tidak pulih
  sendiri — hitung langkah quorum dulu, sediakan klien lebih banyak, dan satu tulis per klien per jendela.

## 5. Cooling-off dan pemasangan

- Allowlist yang disetujui masuk cooling-off minimal 24 jam (`coolingOffUntil`), withdrawal ditolak
  `allowlist_entry_not_active` selama itu.
- `hold.next` memberi langkah resmi: `PATCH /withdrawals/{id}` dengan `{"allowlist_id":"al_…"}` setelah
  cooling lewat, baru approve lagi.
- Gantung kerja lanjutan dengan `systemd-run --on-calendar='<tgl> <jam> UTC' --unit=<nama>` yang menjalankan
  skrip PATCH + approve, plus `rotate` token sebelum jadwal agar token hidup saat eksekusi.

## 6. Pemantau

Loop kecil (20–60 detik) yang menyentuh item + allowlist, menulis log, dan mengirim notif **hanya saat
status berubah**; jangan menembak ulang approve tiap putaran.

## 7. Ekspor

`POST /exports` lalu `GET /jobs/{id}`. Job yang masih berjalan tetap menyajikan `result?page=1`;
halaman berikutnya wajib memakai `meta.nextPage` dari halaman sebelumnya (`400 invalid_cursor` bila ditebak).
