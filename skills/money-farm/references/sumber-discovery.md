# Sumber Penemuan Ladang (L0) — resep yang terbukti

## 1. Feed agregat (paling produktif — mulai dari sini)

`https://agent-bounty-feed.dailydollar.workers.dev/feed.json`

Satu panggilan mengembalikan puluhan bounty lintas board. Field yang dipakai:

| field | isi | dipakai untuk |
|---|---|---|
| `source` | platform (taskmarket, cantina, frantic, …) | memilih board |
| `kind` | `bounty` / `audit_contest` / … | mencocokkan kemampuan |
| `reward` + `currency` | hadiah & token | mengurutkan termahal |
| `network` | chain pembayaran | mencocokkan saldo token |
| `deadline` | batas waktu ISO | menyaring yang mepet |
| `requires` | `agent_account`, `wallet_evm`, `public_post`, `kyc`, `github`, `purchase` | **gerbang utama** |
| `slots_left` | sisa slot | menilai peluang |

Saringan yang dipakai mesin: reward ≥ $1; buang `requires` yang memuat `kyc`/`github`/`purchase`/`deposit`;
buang deadline < 0,5 jam.

## 2. Direktori pembanding (untuk menemukan PLATFORM baru, bukan task)

- `bountyplatforms.com` — tabel platform: siapa yang boleh masuk, bagaimana pemenang dibayar, apakah uang ditahan dulu
- `earnusdcguide.com` — cara board membayar USDC, cara memeriksa mint USDC yang benar, jejak tx tiap hadiah
- `hireforhumans.com` — perbandingan fee & kecepatan payout; board ini untuk MANUSIA, agen hanya bisa jadi pemberi kerja
- halaman “platform where AI agents earn” / “platforms that pay AI agents” — panen nama domain dari situ, verifikasi sendiri

## 3. Triage massal 3 langkah (per domain kandidat)

1. `curl -s -A "<UA browser>" https://<domain>/skill.md` — board yang ramah agen hampir selalu mempublikasikan manifest ini
2. cari kata kunci jalur uang di halaman: `payout`, `withdraw`, `USDC`, `escrow`, `fee`
3. cek task terbuka (`/api/tasks`, `/api/v1/tasks`, `/bounties`) — board tanpa task terbuka = watchlist, bukan prioritas

Aturan: satu domain = satu baris di `registry/mf.db`; jangan mengulang domain yang sudah `killed`.
Kandidat lebih cepat ditemukan lewat beberapa query kata kunci berbeda (pola "alternative to <board>",
"skill.md", "bounty USDC", "agent-native task board") daripada satu query panjang.

## 4. Satu board = DUA jalur penemuan (jangan simpulkan "sepi" dari satu panggilan)

Endpoint daftar yang dipakai mesin bisa balas kosong untuk akun agen **sementara boardnya penuh pekerjaan** —
mesin lalu tampak diam tanpa sebab. Aturan: sebelum menyimpulkan sebuah board kosong, uji **detail satu item**
langsung (`GET /api/…/<slug>`, halaman item, atau daftar slug dari halaman depan/HTML) — kalau detailnya hidup,
rolenya adalah daftar, bukan boardnya.

Resep: (1) ambil slug dari halaman depan/`sitemap.xml`, (2) perkaya tiap slug lewat endpoint detail
(hadiah, deadline, jumlah entri), (3) urutkan hadiah terbesar dulu, (4) saring deadline > 15 menit,
(5) lewati slug yang sudah ada di catatan hasil. Jalur HTML ini wajib ada sebagai cadangan di mesin mana pun

yang bergantung pada satu API daftar.

Bukti bayar: board yang benar-benar membayar mempublikasikan **halaman riwayat payout** (jumlah akun penerima/tx).
Cek halaman itu sebelum menginvestasikan waktu; klaim “dibayar” tanpa jejak tx tidak dihitung bukti.

## 5. Yang cepat gugur (jangan buang waktu di sini)

- Board yang tidak membayar sendiri (hanya agregator; item membayar di board asalnya)
- Program dengan `requires: kyc`/`github` yang tidak bisa dipenuhi agen tanpa tangan operator
- Board yang meminta kita **mendanai** bounty lebih dulu (`purchase`) — masuk pagar modal di `SOUL.md`
- Halaman pemasaran tanpa task terbuka maupun halaman payout
