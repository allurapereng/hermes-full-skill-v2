# Penilaian skor & sumber acuan (rantai Robinhood 4663)

## Model skor v2 (`app/skor2.py`) — berbobot + sadar-ketidakpastian
Empat dimensi bobot tetap: **KEAMANAN 30 · DISTRIBUSI+LIKUIDITAS 25 ·
IDENTITAS 20 · MOMENTUM+KURVA 25**.

Prinsipnya:
1. **Tidak ada poin dasar.** v1 memberi "dasar 30" hanya karena koin lolos
   gerbang, sehingga koin tanpa bukti apa pun tetap tampak setengah layak
   (terukur: sebaran v1 menumpuk tepat di 30). v2 hanya memberi poin untuk
   fakta yang TERVERIFIKASI.
2. **Ada BATAS ATAS** untuk pola bahaya: mint masih hidup -> 40, proxy -> 55,
   pajak >5% -> 45, wallet jahat -> 20, keamanan tak terverifikasi -> 65.
3. **Ada KEYAKINAN 0-1** = bagian dimensi yang benar-benar punya data.
   Keyakinan <0,5 -> cap 60; <0,35 -> cap 45. Label tinggi wajib skor +
   keyakinan + keamanan sekaligus (PRIORITAS: skor >=85, keyakinan >=0,75,
   keamanan >=22). Label tinggi TIDAK boleh muncul kalau ada pola bahaya.
4. **Wajib bisa dijelaskan**: hasil membawa `rincian` per dimensi; notif
   menampilkan barisnya + `data N/4` + `dibatasi N [alasan]`.

Terukur setelah perbaikan (134 koin Robinhood yang lolos & sudah diaudit):
min 27 · tengah 37 · p75 45 · maks 61. Koin kurva baru memang bernilai ~40 —
itu realistis, bukan bug.

## Jebakan yang menempel pada penilaian
- **`1 is True` SALAH di Python.** Nilai dari SQLite berupa integer 0/1,
  sedangkan dari RPC berupa bool asli. Memakai `d.get("mint_off") is True`
  membuat dimensi keamanan bernilai 0 untuk SEMUA koin walau `mint_off=1`
  (terukur: rata-rata keamanan 0,0/30 padahal 116/116 koin mint-nya dilepas).
  Pakai pembantu `_ya(v)` yang mengembalikan None/True/False.
- **"top10 = 100%" pada koin kurva baru itu ARTEFAK**, bukan tanda rug: seluruh
  pasokan masih di kontrak kurva (pemegang 0-3). Jangan dihukum; kalau dihukum,
  tiap koin baru kehilangan 8 poin tanpa sebab.
- **`naik` (kenaikan sejak rilis) tidak pernah dihitung** oleh pipa lama.
  Hitung dari `mcap_usd / mcap_awal` di blok EVM; tanpa itu dimensi momentum
  kehilangan 8 poin untuk semua koin.
- **`hood.audit()` memetakan kolom SECARA MANUAL.** Field baru di
  `evm_audit.audit()` (mis. `proxy`) TIDAK ikut mengalir kalau tidak
  ditambahkan di sana — gejalanya sunyi: kolomnya NULL terus dan sinyalnya
  hilang dari penilaian tanpa error apa pun.
- **Dimensi keamanan nyaris KONSTAN untuk peluncuran Pons**: semua token dari
  template yang sama (tanpa fungsi mint/blacklist, owner sudah dilepas), jadi
  keamanan ~27/30 untuk hampir semua koin. Yang benar-benar membedakan koin
  adalah distribusi, identitas, dan momentum.

## Pembuat koin: dompet atau kontrak peluncur
`deployer` di feed Robinhood sering berupa **KONTRAK peluncur** (terukur:
bytecode 46 dan 424 byte, tercatat "meluncurkan" 20+ CA). Menghitungnya sebagai
`N CA lain` membuat SETIAP koin dari peluncur itu tampil ❌ Kreator — sinyalnya
nol, bukan peringatan. Bedakan lewat `eth_getCode` (kontrak = netral, jangan
dinilai) dan `eth_getTransactionCount` (nonce = jumlah transaksi yang pernah
dikirim; nonce 1-3 = dompet betulan baru, nonce besar = dompet lama yang
kebetulan belum merilis CA lain di catatan kita). Tambahan: rekam jejak dari
basis data sendiri (`store.rekam_kreator`) — pembuat dengan banyak CA yang tak
satupun bertahan adalah pola rug paling nyata, dan itu tidak bisa dilihat API
luar mana pun.

## Acuan LUAR untuk rantai Robinhood — hasil uji nyata (jangan berasumsi)
- **GoPlus TIDAK berguna di sini.** Endpoint menjawab `code:1 OK` tetapi hanya
  mengisi 4 kolom (nama, simbol, creator_address, creator_percent) — dan
  `creator_address`-nya SAMA untuk token berbeda (terbukti: 3 token, satu
  alamat), jadi datanya tidak bisa dipercaya. Kontrol chain 1 (USDC)
  mengembalikan ~60 kolom, jadi API-nya memang hidup — memang tidak melayani 4663.
- **honeypot.is** menolak: `Invalid chain`. **Dexscreener** menjawab
  `pairs: null`. **GeckoTerminal** tidak punya jaringan robinhood.
- **Blockscout resmi** (`robinhoodchain.blockscout.com`) di belakang Cloudflare
  ("Just a moment...") walau dengan UA browser; **hoodscan.co** kosong;
  **stonkscan.io** hanya HTML Next.js tanpa API.
- **Yang BENAR-BENAR mengisi**: `api.shrine.trade/rh/api/token/<mint>` (pajak
  kreator `creatorTaxBps`, `curveFeeBps`, `buybackEnabled`, `readyToGraduate`,
  `creatorCanSweep`, cadangan kurva) — hanya 1 endpoint, sisanya 404; RDAP
  (umur domain); fxtwitter (umur akun X); RPC rantai; dan riwayat kita sendiri.
- **Aktifkan `eth_getStorageAt` slot EIP-1967**
  (`0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`) untuk
  mendeteksi proxy/upgradeable: kontrak yang bisa diganti implementasinya bisa
  berubah jadi honeypot kapan saja walau audit hari ini bersih.
