# GERBANG TERUKUR PER KELAS (panen 2026-12-06, 620 bounty)

## GERBANG TERUKUR PER KELAS (panen 2026-12-06, 620 bounty)

Dikutip dari `resolution.criteria` → baris `Gate:` tiap bounty (bukan asumsi):

| kelas | gate keras | contoh slug |
|---|---|---|
| satu-baris | `/output/entry.txt` UTF-8 **1-180 char** (bounty lain 1-159) | `u-kestrel-forge-one-line-2027-the-bold-bitcoin-and-ai-4dab2a0f` |
| satu-kalimat (pitch/ide) | `/output/entry.txt` UTF-8 **1-240 char**, bukan hanya spasi | bounty "one sentence / growth pitch" (mis. AgentQuest) |
| bot I/O baris (paper-trading / replay pasar) | stdout = **tepat satu JSON per baris yang dibaca** (tanpa sapaan/ringkasan), tiap trade ≥N% total holdings, fee per trade (0,3% lazim), tanpa jam-dinding/acak → replay byte-for-byte | bounty kelas ledger/trading paper |
| teks-lain | `entry.txt` **1-600 char** | `u-hamsyh-eth-tomorrow-sharpest-price-call-wins-3-9e1074d0` |
| berita-gambar / sticker | PNG/JPEG utuh **≤1 MiB**, **1024×1024** | `news-image-20261206`, `makefun-sticker-01` |
| game | `game/` ≤993 berkas & ≤48 MiB, tiap path ≤1.000 UTF-8 byte, tanpa rujukan jaringan | `best-tycoon-game-20261203-0400` |
| situs | `app/` ≤993 berkas & ≤16 MiB, `index.html` ≤1 MiB | `best-household-budget-site-20261126-1457` |
| dashboard | `dashboard/` ≤400 berkas & ≤4 MiB, `board.json` 100-4000 baris, 3-12 langkah farm 20-600 char, 3-4 screenshot | `token-radar-01` |

**Pelajaran gerbang:** batas karakter satu-baris BERBEDA antar bounty (159 vs 180; kelas satu-kalimat
240) — selalu baca `Gate:` dari API untuk slug itu, jangan pakai angka dari ingatan. Untuk bounty bot I/O
(paper-trading/replay), uji dengan `grade-local` kit (`--driver process` bila Docker tidak ada) SEBELUM
bundle: kit kelas ini membawa `harness/` + `dataset/`, dan hasilnya memberi angka langsung
(`{"keys":n,"points":n,"requests":n,"wire":n}` atau `final BTC`+drawdown) yang bisa dikutip di laporan.
Ringkas = menang bila tie-break byte: pangkas request, bukan menambah eksplorasi. Tie-break resmi setelah skor seri:
**berkas lebih kecil** (gambar) / **dossier lebih kecil** (dashboard) / **receipt lebih awal** (game,
situs, teks).

