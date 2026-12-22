# Alat & perintah nyata di VPS ini

## Status (diverifikasi `command -v`)
| Alat | Path | Status |
|---|---|---|
| forge / cast / anvil | /usr/local/bin | ADA |
| slither | ~/.hermes/tools/.../bin/slither | ADA |
| halmos | ~/.hermes/tools/.../bin/halmos | ADA |
| echidna | /usr/local/bin/echidna | ADA (2.4.0) |
| medusa | /usr/local/bin/medusa | ADA |
| z3 / solc | ~/.hermes/tools/.../bin | ADA |
| aderyn, mythril, semgrep, caracal, manticore, wake | — | **TIDAK ADA** |

Alat yang tidak ada tidak boleh diklaim dijalankan. Bila perlu, pasang dulu dan catat `--version` di ledger.

## Alur cepat
```bash
# 1) kode ter-deploy (bila repo != deploy)
cast code <alamat> --rpc-url <RPC> > impl.hex
cast implementation <proxy> --rpc-url <RPC>

# 2) proyek forge
forge init --no-git poc && cd poc
forge install foundry-rs/forge-std

# 3) sapu otomatis
slither . --config-file slither.config.json

# 4) invariant / stateful
forge test --match-test invariant -vvv
forge test --match-test POC_ -vvv

# 5) simbolik
halmos --function check_ --solver-timeout-assertion 60000

# 6) fuzz kontrak terpisah
echidna-test contracts/Fuzz.sol --contract Fuzz --config echidna.yaml

# 7) fork mainnet
anvil --fork-url $RPC --fork-block-number <N> --port 8599
```

## Aturan fork & port
- Port anvil lab: **8599** (8546/8547 milik panel solscan operator).
- Jangan pernah `pkill -f`; matikan proses lewat PID (`ps -eo pid,args | awk '/[a]nvil --port 8599/'`).
- Bukti PoC disimpan sebagai berkas (log + diff), bukan hanya ringkasan chat.

## Template temuan
```
Judul      : <mekanisme> → <dampak>
Severity   : Critical/High (framework program) + CVSS v3.1
Akar       : file:line + kutipan kode
Mekanisme  : langkah penyerang (aktor, urutan tx, modal flash loan)
Dampak     : angka terukur (wei/token, %, gas)
PoC        : forge test --match-test POC_xxx (lulus 3x) + kontrol negatif
Fix        : patch konkret (kode atau invariant)
Lampiran   : log, diff, skrip
```
