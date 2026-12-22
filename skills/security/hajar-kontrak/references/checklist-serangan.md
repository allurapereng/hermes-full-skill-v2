# Checklist serangan — hajar kontrak (14 kategori, wajib ditandai)

Status: `[x]` diuji · `[-]` tidak relevan (alasan) · `[ ]` utang. Definisi selesai: semua poin bertanda.

## 1. Reentrancy
- [ ] single (external call → state belum final)
- [ ] cross-function (dua fungsi berbagi storage)
- [ ] cross-contract (A→B→A)
- [ ] view/read-only reentrancy (integrator membaca harga saat state setengah jadi)
- [ ] callback ERC-777 `tokensToSend/tokensReceived`, ERC-721 `onERC721Received`, ERC-1155 `onERC1155Received/batch`
- [ ] transient storage (`tstore/tload`) mismatch antar-frame / antar-tx
- [ ] reentrancy menabrak state setengah jadi (nonReentrant hanya di satu entrypoint)

## 2. Akuntansi & Invariant
- [ ] arah pembulatan selalu merugikan protokol, bukan user
- [ ] truncation & precision loss
- [ ] fee-on-transfer & rebasing (saldo aktual vs dicatat)
- [ ] ERC-4626 donation/share inflation attack
- [ ] first-depositor inflation
- [ ] manipulasi share price
- [ ] bad debt & sosialisasi kerugian
- [ ] akrual bunga (per-second vs per-block, indeks utang)
- [ ] urutan update saldo vs transfer

## 3. Oracle
- [ ] harga spot dari pool tipis
- [ ] TWAP window bisa dimanipulasi / di-skip
- [ ] stale price (`updatedAt`, heartbeat)
- [ ] min/max answer Chainlink
- [ ] decimals mismatch oracle vs aset
- [ ] L2 sequencer uptime feed
- [ ] divergensi antar-oracle
- [ ] Pyth confidence lemah / price feed id salah
- [ ] oracle tunggal sebagai SPOF

## 4. Ekonomi & MEV
- [ ] flash loan (pinjam → manipulasi → bayar)
- [ ] sandwich & JIT liquidity
- [ ] likuidasi berantai
- [ ] bank run
- [ ] governance attack via flash loan
- [ ] quorum lewat delegation
- [ ] timelock bypass
- [ ] auction sniping
- [ ] front-run `permit`
- [ ] slippage 0 / `minAmountOut` tidak dicek

## 5. AMM & Kurva Matematika
- [ ] pelanggaran invariant k
- [ ] akuntansi fee (fee diambil dari reserve?)
- [ ] overflow/underflow pada kurva
- [ ] price impact & slippage
- [ ] crossing tick (concentrated liquidity)
- [ ] pembulatan ke nol → mint gratis
- [ ] share LP & akumulator TWAP
- [ ] stuck funds
- [ ] sqrtPrice / tick math

## 6. Upgradeability & Storage
- [ ] storage collision
- [ ] layout mismatch setelah upgrade
- [ ] implementasi belum di-init
- [ ] selector clash (proxiableUUID, diamond facets)
- [ ] re-init initializer
- [ ] beacon & context delegatecall
- [ ] immutable vs storage (nilai beku setelah upgrade)
- [ ] `receive()` di proxy

## 7. Kriptografi & Tanda Tangan
- [ ] EIP-712 domain tanpa chainId / verifyingContract
- [ ] replay lintas chain
- [ ] malleability (s vs −s, v)
- [ ] `ecrecover(0)`
- [ ] nonce reuse
- [ ] permit front-run
- [ ] ERC-1271
- [ ] Merkle proof second-preimage / leaf collision
- [ ] length extension
- [ ] weak randomness (blockhash, prevrandao, timestamp)
- [ ] commit-reveal cacat

## 8. DoS & Gas
- [ ] loop tak terbatas / bergantung input
- [ ] griefing array
- [ ] block gas limit
- [ ] return bomb
- [ ] griefing gas 63/64
- [ ] push payment ke kontrak yang revert
- [ ] refund
- [ ] queue poisoning
- [ ] transfer gagal mengunci alur

## 9. Cross-chain & Bridge
- [ ] replay pesan
- [ ] nonce & chainId
- [ ] asumsi finality
- [ ] alias L1→L2
- [ ] retryable ticket
- [ ] rate limit
- [ ] akuntansi mint/burn
- [ ] wrapped asset 1:1 salah
- [ ] sequencer down
- [ ] forced inclusion
- [ ] EIP-4844 blob

## 10. L2 / Modular / Non-EVM
- [ ] sequencer downtime
- [ ] perbedaan gas opcode
- [ ] `block.number` vs timestamp
- [ ] `blockhash`
- [ ] opcode equivalence
- [ ] alamat precompile
- [ ] CosmWasm/Solana/Move quirk
- [ ] ZK verifier soundness

## 11. Quirk Standar Token
- [ ] ERC-20 tanpa return value
- [ ] double entrypoint
- [ ] `safeMint` callback
- [ ] batch ERC-1155
- [ ] `maxDeposit` ERC-4626
- [ ] hook ERC-777
- [ ] ERC-6909

## 12. Logika Bisnis
- [ ] pembulatan memihak user
- [ ] off-by-one & boundary
- [ ] deadline/expiry
- [ ] slippage
- [ ] state pause
- [ ] blacklist/whitelist bypass
- [ ] cap bypass
- [ ] kebingungan unit (wei vs token vs persen vs bps)
- [ ] decimals mismatch

## 13. Pemerintahan & Admin
- [ ] admin bisa drain?
- [ ] upgrade jahat?
- [ ] migrasi setengah jalan?
- [ ] parameter bisa diset ke nilai yang memecah protokol (fee >100%, collateral factor >1, liquidation threshold terbalik)

## 14. Bukti & Kontrol
- [ ] kontrol negatif se-kelas dijalankan
- [ ] PoC lulus 3×
- [ ] angka dampak terukur (wei/token/gas)
- [ ] kode ter-deploy == repo (codehash/sourcify)
