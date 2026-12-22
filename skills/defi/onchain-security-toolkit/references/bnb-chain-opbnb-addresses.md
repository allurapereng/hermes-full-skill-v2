# Peta kontrak BNB Chain / opBNB (untuk audit drift)

Semua alamat di bawah dibaca DAN diverifikasi dari RPC (chain 56 = BSC, 204 = opBNB, 97 = BSC testnet).
Jangan percaya daftar ini apa adanya — ukur ulang dengan perintah di bagian akhir sebelum dipakai; alamat bisa berpindah
setelah upgrade.

## RPC
```
BSC mainnet    https://bsc-dataseed.bnbchain.org            (chainId 56)
BSC testnet    https://data-seed-prebsc-1-s1.bnbchain.org:8545  (chainId 97)
opBNB mainnet  https://opbnb-mainnet-rpc.bnbchain.org        (chainId 204)
```

## L1 (BSC mainnet) — kontrak bridge opBNB
| Peran | Alamat | Catatan |
|---|---|---|
| OptimismPortal (proxy) | `0x1876EA7702C0ad0C6A2ae6036DE7733edfBca519` | impl `0xe791Cd81ad028bb5d3543d78182806a920802e47` (Sourcify full match) |
| L2OutputOracle (proxy) | `0x153CAB79f4767E2ff862C94aa49573294B13D169` | impl `0x91A498c1af81e6639f724e37144953d5841b208e` (Sourcify full match) |
| SystemConfig (proxy) | `0x7AC836148C14c74086D57F7828F2D065672Db3B8` | impl `0x0be96fcB5eCCA87c775344fB76A3A1C6146cA5Fd` |
| L1CrossDomainMessenger | `0xd95D508f13f7029CCF0fb61984d5dfD11b879c4f` | version 1.4.0 |
| L1StandardBridge | `0xF05F0e4362859c3331Cb9395CBC201E3Fa6757Ea` | version 1.1.0 |
| L1ERC721Bridge | `0xCB4CD5B74A2f2D75076Fb097Da70cEF5FEaC0428` (impl) | version 1.1.0 |
| L1StandardBridge (impl) | `0x6df37de57D50eC5a0600510eB8F563F538BDc403` | version 1.1.0 |
| ProxyAdmin | `0x27a591Ec09AAfEEb39d7533AEf7C64E0305D1576` | |

Nilai peran saat terakhir dibaca: `GUARDIAN` portal = `0xAAA1092d8eFed84F25632C39f02361244739eCaA`, `CHALLENGER` oracle =
ALAMAT YANG SAMA (dua peran, satu kunci), `PROPOSER` = `0xc235c904AD9EfcABfF4628E3279994A4c0A9d591`, `owner` SystemConfig =
`0x47D406f5faa74f8600870f8c0053D20AEB1F0D36`, `paused` = false, `FINALIZATION_PERIOD_SECONDS` = 604800 (7 hari),
`SUBMISSION_INTERVAL` = 3600, `L2_BLOCK_TIME` = 1, `version()` oracle = 1.3.0, batcherHash = `0xef8783382eF80Ec23B66c43575A6103dECA909c3`.

## L2 opBNB — predeploy `0x42000000000000000000000000000000000000XX`
Implementasi predeploy berada di alamat deterministik `0xc0d3c0d3c0d3c0d3c0d3c0d3c0d3c0d3c0d3` + 2 byte terakhir
(mis. `0xc0d3c0d3c0d3c0d3c0d3c0d3c0d3c0d3c0d30016` untuk L2ERC721Bridge) — bukan slot ERC-1967 biasa.

| Predeploy | Nama | version() terbaca |
|---|---|---|
| …0000 | L2ToL1MessagePasser | 1.0.0 |
| …0002 | LegacyMessagePasser | 1.0.0 |
| …0007 | L2CrossDomainMessenger | 1.4.0 (seragam dengan L1 1.4.0) |
| …0010 | L2StandardBridge | 1.1.0 (seragam dengan L1 1.1.0) |
| …0011 | L2SequencerFeeWallet | 1.1.0 |
| …0012 | OptimismMintableERC20Factory | 1.1.0 |
| …0013 | L1BlockNumber | 1.0.0 |
| …0014 | GasPriceOracle | 1.1.0 |
| …0015 | L1Block | 1.2.0 |
| …0016 | L2ERC721Bridge | **1.0.0** ← tertinggal dari L1 1.1.0 |
| …0017 | OptimismMintableERC721Factory | 1.2.0 |
| …0019 / …001a | BaseFeeVault / L1FeeVault | 1.1.0 |

## Status temuan atas target ini
- OptimismPortal & L2OutputOracle = **stok upstream** (Sourcify full match; `L2OutputOracle` identik byte-for-byte di dua
  kompilasi). Kelas "fork drift" di dua kontrak itu tertutup.
- Kandidat yang BELUM terbukti: pasangan versi `L2ERC721Bridge 1.0.0` vs `L1ERC721Bridge 1.1.0`.
- Sentralisasi: satu alamat memegang GUARDIAN portal + CHALLENGER oracle (Info / biasanya OOS).

## Ukur ulang
```bash
export PATH=$PATH:/root/.foundry/bin
R56=https://bsc-dataseed.bnbchain.org; R204=https://opbnb-mainnet-rpc.bnbchain.org
cast chain-id --rpc-url $R56                      # pastikan 56
cast storage 0x1876EA7702C0ad0C6A2ae6036DE7733edfBca519 \
  0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $R56
cast call 0x1876EA7702C0ad0C6A2ae6036DE7733edfBca519 "GUARDIAN()(address)" --rpc-url $R56
cast call 0x153CAB79f4767E2ff862C94aa49573294B13D169 "CHALLENGER()(address)" --rpc-url $R56
for n in 0007 0010 0016; do echo -n "$n "; cast call 0x420000000000000000000000000000000000$n "version()(string)" --rpc-url $R204; done
curl -s "https://sourcify.dev/server/v2/contract/56/<address>?fields=sources" -o src.json
```
