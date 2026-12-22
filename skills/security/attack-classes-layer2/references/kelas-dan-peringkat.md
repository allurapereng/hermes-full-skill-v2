# Peringkat realistis & urutan belajar

| Kelas | Modal | Timing | Frekuensi | Nilai |
|---|---|---|---|---|
| initialize / ProxyAdmin EOA | gas | rendah | sedang | sangat tinggi |
| Root 0x0 bridge (pola Nomad) | gas | rendah | langka | sangat tinggi |
| Chainlink stale/band | gas | sedang | sedang | tinggi |
| Fee-on-transfer / rebasing | gas | rendah | sedang | sedang |
| Rounding direction | gas | tinggi (loop) | tinggi | rendah–sedang |
| Merkle / claim ganda | gas | rendah | sedang | sedang |
| _safeMint reentrancy | gas | rendah | rendah | sedang |
| CREATE2 pre-fund | gas | sedang | langka | tinggi |
| Governance flash loan | gas | tinggi | rendah | sangat tinggi |
| Sandwich / JIT | pinjaman | sangat tinggi | selalu ada | rendah per tx, besar akumulatif |
| TWAP lintas blok | nyata | tinggi | sedang | tinggi |

## Urutan belajar (dipakai untuk menajamkan mesin)
1. Hari 1–3: jalankan ulang 10 PoC DeFiHackLabs kelas A/B — coba sendiri dulu, baru bandingkan write-up.
2. Minggu 1: slither + aderyn ke 20 kontrak acak; baca manual tiap temuan.
3. Minggu 2: recon 50 kontrak `owner()==0x0` atau `initialized()==false`, verifikasi satu-satu dengan `cast`.
4. Minggu 3: satu protokol, diff ke upstream, invariant test Foundry, Echidna 24 jam.
5. Minggu 4: bot kecil — subscribe mempool, deteksi tx `initialize`/`upgrade`/`setOracle`, kirim bundle.
