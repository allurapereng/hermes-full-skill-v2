## Membaca hasil entri (dari server, jangan menebak)

`taskmarket --network <net> task get <TSK-ref>` memuat semua angka penentu:

| Field | Arti |
|---|---|
| `status` / `phase` | `open`+`active` = masih berjalan; `completed`+`resolved` = sudah diputus |
| `submissionWindowOpen` | `false` = tak menerima kiriman lagi (sering tetap `status: open`) |
| `submissionCount` | jumlah pesaing — dasar menilai peluang sebelum mengerjakan |
| `awardCount` | **0 pada task yang masih berjalan = belum ada yang dibayar**; jangan laporkan menang/kalah |
| `awards[]` / `winningSubmission` | pemenang + `settlementTxHash`; bandingkan `awards[].submissionId` dengan id kiriman kita untuk memastikan apakah kita pemenangnya |

Dokumentasi menyebut `--network all` untuk `task list`, tetapi pada build yang dipakai ia DITOLAK (`No network selected`) — enumerasi per jaringan (`base`, lalu `tempo`) dan baca JSON dari kurung `{` pertama. Jangan mengarang id: `task submit` menuntut `0x` + tepat 64 hex yang diambil dari `task get` → `data.id`; ref `TSK-…` hanya untuk tampilan, dan menurunkan id palsu (hash ref) ditolak `invalid_task_id`.

