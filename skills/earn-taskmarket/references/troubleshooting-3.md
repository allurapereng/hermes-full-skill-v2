# lanjutan

| 429 `This wallet has requested 200 upload URLs in the last 24 hours` | batas **per wallet per 24 jam**, bukan per task — menembak berulang hanya memperpanjang jendela dan membakar siklus. Coba 1 submission / 30 menit; begitu 429 muncul, tidur 1 jam. Sebelum mencoba pastikan entri lolos gerbang kualitas supaya percobaannya tidak sia-sia |
| ingin tahu task mana yang benar-benar TANPA gerbang TAP | jangan menebak dari jaringan: ambil `task get` per kandidat lalu terima bila `verifiedBy` **TIDAK memuat** entri `tap:…` — task Base terukur `verifiedBy: []` sehingga lane itu tetap jalan PENUH walau direktori kunci TAP di server rusak (`'TAP key … is not in the key directory'` menolak SEMUA task Tempo). Saat TAP tumbang: pindahkan sesi ke task yang `verifiedBy`-nya kosong, jangan hentikan platform |

> lanjut: `references/troubleshooting-2.md`

