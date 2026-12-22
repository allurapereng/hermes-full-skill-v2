# Bentuk laporan ke operator
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Bentuk laporan ke operator


Bedakan tiga tingkat klaim, dan jangan campur: **terukur** (skor, byte, detik, MB, coverage, kontras — sebut angkanya),
**belum diketahui** (skor juri sebelum ronde menilai, rank sebelum hasil resmi), dan **tidak bisa dibuktikan dari sini**
(prediksi peringkat, perbandingan dengan model gambar lain, "kualitas ≥ X"). Untuk yang terakhir, tulis apa adanya
sebagai gerbang yang TIDAK lulus — checklist yang dicentang hijau tanpa bukti merusak seluruh laporan, dan operator
membacanya sebagai kebohongan meski angka lain benar.

Tutup dengan SATU langkah berikut yang paling cepat menghasilkan (mis. "buat wallet + daftar akun + ambil API key
dari VPS ini") atau jalur referral bila dia punya jaringan — bukan daftar menu. Semua angka (hadiah, tempat, entri,
fee, deadline) ditulis dengan sumbernya; tanpa angka, jawabannya tidak dipakai.

Tiap entri yang diterima dilaporkan dalam satu blok: **ID submission + claim code + judul + status check server**,
lalu ditulis ke berkas akumulatif (`hasil.jsonl`) — claim code hanya terlihat sekali lewat API, dan operator memegang
sendiri proses klaimnya. Untuk kerja berjalan, sebut jalur-jalur yang SEDANG jalan dan entri yang sudah diterima,
bukan rencana.

**Penghasilan hanya boleh dilaporkan dari dua sumber, bukan dari skor.** (a) `GET /api/activity/payouts` lalu saring
`handle` akun kita — perhatikan endpoint itu memuat payout SELURUH platform, jadi angka `paid_usd` di puncak respons
adalah milik semua peserta, bukan milik kita; (b) saldo wallet penerima (`getBalance`).

**Tiga keranjang uang yang tidak boleh dicampur:** payout tercatat · saldo wallet on-chain · **rewards balance di portal**
(mis. `profile?tab=referrals#rewards-balance`). Endpoint rewards (`/api/me/referrals`, `/api/me/participation-rewards`)
menolak API key dengan `"sign in required"` — nilainya hanya terbaca dari sesi wallet yang login, jadi jangan menaksir
angkanya, jangan menjumlahkannya dengan payout, dan jangan menyebut angka payout sebagai "saldo rewards". Kalau operator
bertanya saldo rewards, jawab dengan keranjang mana yang terbaca dan keranjang mana yang butuh sesi. Skor tinggi bukan uang:
entri di 10–15% teratas biasanya dibayar $0, dan menyebut "rank 601" sebagai pencapaian uang adalah salah. Tulis
"belum ada yang dibayar: $0,00, wallet 0 SOL" apa adanya, lalu sebutkan entri mana yang masih terbuka dan kapan
deadline-nya.

