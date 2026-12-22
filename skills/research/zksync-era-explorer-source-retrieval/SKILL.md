---
name: zksync-era-explorer-source-retrieval
description: 'Use when explorer API blocked but verified source needed.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

# Explorer source retrieval (jalur publik tanpa API key)

Use when: API explorer (`/evm-explorer-api/*` atau host API terpisah) **403 Cloudflare / butuh API key** dari
vantage kita, tetapi situs explorer-nya sendiri masih terbuka. Pola ini berlaku untuk banyak front explorer:
Matter Labs "EVM Explorer" (zkSync-Era chains) maupun Socialscan (mis. Cronos mainnet, chain 25).

## Key insight

Verified source files are served as plain text by the **same CF-unblocked Next.js host**, keyed by the
`s3FileKeys` array already embedded server-side in the address page HTML.

## Steps

1. `GET https://<explorer>/address/<ADDR>` -- must be HTTP 200 (Next.js app; NOT the API host).
2. Extract JSON between `<script id="__NEXT_DATA__" ...>` and `</script>`.
3. Read `props.pageProps`:
   - `data.contract` -> `status` (`Matched`/`Unverified`), `name`, `abi`, `bytecode`,
     `isEvmLike`, `zkSolcVersion`, `implementation`, `s3FileKeys[]`
   - `implementationContract` -> same shape for a verified proxy's logic contract
4. For each key K in `s3FileKeys` (format `0xADDR/<relative/path.sol>`):
   `GET https://<explorer>/contract/<networkSlug>/<K>` -> `text/plain` source.
   - `networkSlug` comes from the JS bundle config key `CONTRACT_FILES_PATH_PREFIX`
     (Cronos zkEVM mainnet = `cronos-mainnet-zkevm`).
   - Example: `/contract/cronos-mainnet-zkevm/0xB7f4.../contracts/core/Vault.sol`
5. If `implementation` is set but `implementationContract` is empty, the logic is **Unverified**
   -> no source on-chain; decompile bytecode or record the gap honestly.

## Varian EVM klasik (mis. Cronos mainnet via `explorer.cronos.com`)

Alur sama, tiga bedanya yang mahal kalau salah:

1. **Kunci S3 SUDAH memuat alamatnya.** Nilai kunci berbentuk `0xADDR/contracts/Vault.sol`, jadi URL unduh = 
   `https://<explorer>/contract/<slug>/<key>` — **jangan menempelkan alamat dua kali** (`/contract/<slug>/<addr>/<addr>/...`
   menghasilkan 403/404 padahal halaman address-nya 200). Gejala salah-tempel: satu alamat "tidak terverifikasi"
   sementara yang lain berhasil.
2. **Ekstraksi kunci boleh longgar**: regex `"(0x[0-9a-fA-F]{40}/[^"]+\.sol)"` atas HTML halaman address sudah cukup
   bila `__NEXT_DATA__` tidak rapi; 0 kunci = alamat itu memang belum terverifikasi.
3. **Proxy di rantai EVM klasik sering EIP-1167 (clone 45 byte)**, bukan EIP-1967. Cara mendapat implementasi:
   - baca bytecode (`cast code <addr> --rpc-url <rpc>`), cocokkan pola
     `363d3d373d3d3d363d73<20-byte impl>5af43d82803e903d91602b57fd5bf3` → alamat impl 20 byte di tengah;
   - untuk proxy yang benar-benar EIP-1967: `cast storage <proxy> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`
     lalu ambil 20 byte terakhir (`0x…` di akhir) sebagai impl.
   - kode sepanjang ~45 byte di alamat kontrak = clone; jangan mencari selector di situ.

Sebelum memakai sumber hasil tarikan untuk klaim keamanan (wajib):
- **bandingkan alamat impl PRODUKSI dengan folder sumber yang diaudit** (slot EIP-1967 / hasil ekstraksi clone) — kalau
  beda, sumber itu kode lama dan semua klaim gugur;
- **cari selector 4-byte fungsi sasaran di bytecode IMPL** (`cast sig` lalu grep pada `cast code <impl>`), bukan di
  proxy (proxy hanya delegator ~2 KB yang meneruskan semua panggilan);
- baru sesudahnya cek saklar hidup kontrak (`isLeverageEnabled`, `isSwapEnabled`, `inPrivateLiquidationMode`,
  `maxGasPrice`, whitelist/liquidator) — cacat pada pintu yang tertutup = LATENT, bukan Critical.

## Pitfalls

- API paths under the explorer host (e.g. `/api/v1/addresses/<a>`) 301/404; the API lives on a
  **separate** CF-blocked host -- do not waste calls there.
- Dedupe scope addresses by lowercase; `s3FileKeys` are case-sensitive.
- Throttle ~0.1-0.25 s/file; ~100 contracts is ~1500 files. Make the harvester resumable (JSON index).
- zkSync-Era chains are **not EVM**: `anvil --fork-url` yields a fork but `eth_call` fails
  (`Excess blob gas not set`, then decode errors) because contracts are zkSolc/zkEVM bytecode
  (`isEvmLike:false`, `zkSolcVersion`). A PoC must compile the *source* locally, not fork bytecode.

## Cross-check

Sourcify (`https://sourcify.dev/server/v2/contract/<chainId>/<addr>`) rarely indexes zkEVM chains
(Cronos zkEVM 388 -> 404); it does index the Ethereum side.

## When to Use

- API explorer (`/evm-explorer-api/*` atau host API terpisah) kena 403 Cloudflare / butuh API key, tetapi situs explorer masih 200.
- Butuh sumber kontrak terverifikasi dari halaman `address` via `__NEXT_DATA__` → `s3FileKeys[]` → `/contract/<networkSlug>/<key>`.
- Perlu membedakan proxy EIP-1167/EIP-1967 dan memastikan source yang ditarik cocok dengan implementasi produksi.

- Bukan untuk: chain dengan API explorer terbuka (pakai API/Sourcify langsung), atau audit tanpa sumber terverifikasi (decompile bytecode, jangan mengklaim).

## Alur kerja

1. `GET https://<explorer>/address/<ADDR>` harus 200 dari host Next.js (bukan host API).
2. Ekstrak JSON di antara `<script id="__NEXT_DATA__" ...>` dan `</script>`; baca `props.pageProps.data.contract` (`status`, `name`, `abi`, `bytecode`, `isEvmLike`, `zkSolcVersion`, `implementation`, `s3FileKeys[]`) dan `implementationContract` untuk proxy.
3. Untuk tiap key K (`0xADDR/<rel>.sol`): `GET https://<explorer>/contract/<networkSlug>/<K>` → `text/plain`. `networkSlug` dari bundle key `CONTRACT_FILES_PATH_PREFIX` (mis. `cronos-mainnet-zkevm`).
4. Bila `implementation` ada tapi `implementationContract` kosong → logika Unverified; decompile atau catat gap.
5. Cross-check: cocokkan alamat impl produksi (EIP-1967 slot / ekstraksi clone 45 byte) dengan folder sumber; grep selector 4-byte di bytecode IMPL, bukan proxy; baru cek saklar hidup kontrak.

## Perintah nyata

```bash
curl -s -o addr.html -w '%{http_code}\n' "https://<explorer>/address/<ADDR>"
python3 - <<'PY'
import re, json
h = open('addr.html').read()
m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
c = json.loads(m.group(1))['props']['pageProps']['data']['contract']
print(c['status'], c.get('implementation'), len(c.get('s3FileKeys', [])))
PY
curl -s "https://<explorer>/contract/<networkSlug>/<KEY>" -o Vault.sol
cast code <ADDR> --rpc-url "$RPC" | head -c 200
cast storage <PROXY> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url "$RPC"
```

## Jebakan

- Jangan menempelkan alamat dua kali di `/contract/<slug>/<addr>/<addr>/...` — 403/404 padahal halaman address 200.
- `s3FileKeys` case-sensitive; dedupe alamat pakai lowercase, tapi kunci jangan dinormalisasi.
- Throttle ~0.1–0.25 s/file (~1500 file untuk ~100 kontrak); harvester wajib resumable dengan indeks JSON.
- Chain zkSync-Era bukan EVM: `anvil --fork-url` bisa fork tapi `eth_call` gagal (`Excess blob gas not set`); PoC harus compile source lokal.
- Proxy EVM klasik sering clone EIP-1167 45 byte, bukan EIP-1967; kode ~45 byte = clone, jangan cari selector di situ.

## Verifikasi

- Status `Matched` dan `len(s3FileKeys) > 0`; satu berkas `.sol` terunduh dengan HTTP 200 dan isi kontrak yang masuk akal.
- Alamat impl produksi == folder sumber yang ditarik; kalau beda, semua klaim gugur.
- Selector 4-byte fungsi sasaran muncul di `cast code <impl>`, bukan hanya di proxy.
- Uji satu alamat unverified: harus 0 kunci / status Unverified, bukan error yang sama.

## Sumber

Sumber asli: `kurasi-hermes` — skill riset explorer source retrieval

- https://explorer.zksync.io/
- https://docs.zksync.io/build/tooling/block-explorer/
- https://sourcify.dev/
- https://github.com/matter-labs/block-explorer-v2
