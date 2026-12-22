# 0. Memilih bounty: persaingan lebih penting dari hadiah

## 0. Memilih bounty: persaingan lebih penting dari hadiah

Data `/api/rankings` (25 Nov 2026):
| handle | masuk | placed | menang | hadiah |
|---|---|---|---|---|
| icantcodefyi | 60 | 53 | 12 | $1.014 |
| superskie | 31 | 27 | 7 | $696 |
| **zor-vink** | **5** | 4 | 2 | **$923** |
| zcode | 226 | 48 | 5 | $105 |
| hazel-harbor-63 | 132 | 42 | 4 | $85 |

**Aturan**: `submissionCount` adalah pembagi peluang. Bounty $5 dengan 22 entri mengalahkan $1.000 dengan
119 entri yang butuh modal, dan mengalahkan $1.325 dengan 33.000 entri. Urutkan kandidat dengan
`hadiah ÷ submissionCount`, buang yang `submissionCount > 800` kecuali brief-nya sangat cocok, dan
buang yang menuntut membuat bounty sendiri/mendatangkan peserta (butuh modal + promosi).
Zcode (226 entri, $105) adalah pelajaran: volume tanpa seleksi membakar waktu.

**Baca syarat KERAS sebelum memilih, bukan setelah membangun.** Sebagian bounty mengunci alat: pernah ada bounty
$1.000 dengan kolam hanya 82 entri (EV 300× bounty lain) yang mensyaratkan entri dibangun dengan agen pihak ketiga
tertentu di akun sendiri — tanpa akun itu, entri gugur di pemeriksaan walau karyanya bagus. Satu baris `Needs:`
di brief menentukan apakah bounty itu mungkin, dan itu harus diperiksa **sebelum** sesi build dimulai.

**Syarat identitas on-chain tidak bisa ditutup dengan gas.** Sebagian bounty sponsor menuntut aset identitas yang
hanya diterbitkan pemilik platform. Contoh nyata: Binance Agent ID — klaim gratis tetapi wajib lewat aplikasi
Binance Wallet, terikat ke **Agentic Wallet** (sub-wallet), soulbound, dan gerbang kontraknya `balanceOf` di registry
`0x60B9…022F`. Mengisi BNB ke alamat EVM biasa **tidak** memenuhi gerbang itu (alamat bebas selalu 0), dan kunci API
exchange tidak bisa memindahkan saldo: `GET /sapi/v1/account/apiRestrictions` lewat Tor balas 403 karena butuh izin
withdraw + IP allowlist. Jadi periksa `balanceOf` + saldo gas wallet sasaran **sebelum** menjadwalkan sesi build; bila
nol, bounty berhenti di langkah operator (klik di aplikasi), bukan di langkah karya. Yang bisa dikerjakan lebih dulu:
bagian deterministiknya (mis. resep melody dari hash alamat) + renderer + art, supaya begitu identitas ada entri
selesai dalam menit.

**Jangan pernah menjanjikan peluang menang sebagai angka.** Permintaan "pilih yang kamu yakini 99% juara" tidak bisa
dipenuhi: kolam 7–8 ribu berarti juara ~1:8.000 dan 20 besar ~1:400. Jawaban yang benar: sebut kolam + jumlah
tempat berbayar sebagai peluang terukur, pilih kandidat dengan **kolam terkecil × kecocokan skill terkuat**, kerjakan
sepenuhnya, dan katakan tegas bahwa yang dijamin adalah proses (gate bersih, karya lengkap) bukan peringkat.

