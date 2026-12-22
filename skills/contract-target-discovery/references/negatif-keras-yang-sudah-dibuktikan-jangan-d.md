## Negatif keras yang sudah dibuktikan (jangan diulang)

Diukur pada 37.523 alamat (22 jendela blok, 5 rantai) + 1.309 alamat Polygon + 1.311 Base + 114 Ethereum:

- **ProxyAdmin `owner() == 0x0` BUKAN berarti bisa diambil alih.** Semua 5 kasus adalah ProxyAdmin OZ v5 yang sudah renounce: hanya mengekspos `upgradeAndCall`, dan `upgradeTo`/`upgradeAndCall` dari wallet luar **revert**. Proxy-nya beku, bukan terbuka. (Kontrol negatif impl `0x…0001` dipakai agar fallback tidak dilaporkan lolos.)
- **Admin EOA/multisig** = butuh tanda tangan pemilik (`required()=3`), bukan satu tx. Kontrak yang isinya dana besar (ETH + stablecoin) BUKAN berarti bisa diambil: tanpa kunci admin tidak ada jalur self-executable, dan uji fork yang benar harus mencetak `profit: 0` sebagai bukti honest zero — bukan meninggalkan kandidat menggantung di antrean sebagai "target berdana".
- **Penghuni saldo besar bukan vault**: pool Aave/Uniswap/Balancer, Permit2, router, smart account EIP-7702, clone EIP-1167 (172 byte). Kelas `withdraw(address)` hampir tak berlaku untuk mereka — jalurnya `execute`/`userOp`/`collect` ber-owner.
- Guard yang benar-benar menghadang dan terbukti: `NotOwner`, `OwnableUnauthorizedAccount`, `CallerNotPoolAdmin` (aUSDC), `AccessControlUnauthorizedAccount`, `Only factory can withdraw`.
- `payout()` gaya lottery membayar **pemegang tiket acak**, bukan pemanggil; `claim()` bisa terkunci bertahun (OxLegion: baru terbuka Des 2028).
- Kontrak BERUMUR yang menyimpan dana: 80 `Forwarder` dengan `collect()` — semuanya `onlyOwner` (119,85 ETH), jadi nilai tapi bukan jalan gratis.
- **Jalur gratis tanpa modal sudah diukur habis dan hasilnya nol, di banyak rantai:** Ethereum 405 kontrak (47 proxy tanpa admin, 90.349 ETH), BSC 417, Polygon 309 (57 pegang token termasuk 6,17 juta USDC), Arbitrum 187, Optimism 500, Base 471 — semua berakhir `NotOwner`/`AccessControlUnauthorizedAccount`/`onlyFromCrossDomainAdmin`/`FeeCollectorBadRole`. Kelas `initialize` juga kosong: 21.337 kontrak bersaldo, 11.182 proxy, 8 dengan `owner()==0x0`, kedelapannya revert `InvalidInitialization`. Corong faucet/drip: 99.699 alamat → 973 `eth_call` → 18 lolos → 16 membalas `0x0` (dompet belum berhak).
- **Kalau kelas ini sudah nol di ≥3 rantai, pindah ke audit KODE (repo program berbayar), jangan menembak lebih banyak alamat.** Biaya on-chain hanya membakar gas tanpa informasi baru; nilai berikutnya ada di bug kode yang bisa jadi laporan bounty.

> lanjut: `references/negatif-keras-yang-sudah-dibuktikan-jang-2.md`
