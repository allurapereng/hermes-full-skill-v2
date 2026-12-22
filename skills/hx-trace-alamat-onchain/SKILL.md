---
name: hx-trace-alamat-onchain
description: 'Use when melacak jejak alamat atau tx di rantai EVM.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: crypto
tags: [evm, trace, erc4337, bundler, transfer-log, rpc]
triggers: [lacak asal dana, trace tx EVM, pisahkan bundler dari pembayar, internal transaction]
dependencies: [curl, python3, rpc-url]
metadata:
  hermes:
    category: crypto
    tags: [evm, trace, erc4337, bundler, transfer-log, rpc]
    related_skills: [onchain-contract-verification, hx-anvil-fork-uji]
---

# Trace jejak alamat / transaksi di rantai EVM

Trace yang benar menjawab empat hal: uang dari mana, ke mana, lewat kontrak apa, dan siapa pembayarnya
sebenarnya. Trace yang salah menjawab "tx.from" lalu berhenti — padahal itu sering relay, bukan pelaku.

## When to use

- Perlu tahu asal dan tujuan dana sebuah alamat atau tx.
- Perlu memisahkan pembayar sebenarnya dari relay/fasilitator.
- Perlu membuktikan sebuah alamat milik siapa (pola perilaku), bukan menebak dari label.

Bukan untuk: menulis kontrak, mengaudit Solidity, atau menghitung harga token.

## Prasyarat

- URL RPC EVM (Base/Ethereum/Polygon/…) yang masih hidup; taruh di `$RPC`.
- Alamat atau tx hash target di `$T` (0x + 40/64 hex).

## Prosedur

1. Pastikan RPC hidup dan rantainya benar sebelum menyimpulkan apa pun:
```bash
export RPC="https://…" T="0x…"
curl -s -X POST "$RPC" -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}'
```
2. Baca tx langsung (bukan lewat explorer berbayar):
```bash
curl -s -X POST "$RPC" -H 'content-type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"eth_getTransactionByHash\",\"params\":[\"$T\"]}"
```
3. Baca penerima logika, bukan hanya `from`/`to`: ambil receipt dan periksa log Transfer (topic0 `0xddf252ad…`) — `topic1` = pengirim sebenarnya, `topic2` = penerima.
```bash
curl -s -X POST "$RPC" -H 'content-type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"eth_getTransactionReceipt\",\"params\":[\"$T\"]}" \
  | /usr/bin/python3 -c "import json,sys;r=json.load(sys.stdin)['result'];print(len(r['logs']),'log');[print(l['address'],l['topics'][0][:10],l['topics'][1][-40:] if len(l['topics'])>1 else '',l['topics'][2][-40:] if len(l['topics'])>2 else '') for l in r['logs'][:20]]"
```
4. Sapu riwayat Transfer alamat target dengan potongan 5.000 blok (rentang besar dibalas kosong senyap):
```bash
/usr/bin/python3 - <<'PY'
import json,os,urllib.request
rpc=os.environ["RPC"]; addr=os.environ["T"].lower(); now=int(json.load(urllib.request.urlopen(urllib.request.Request(rpc,data=json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_blockNumber","params":[]}).encode(),headers={"content-type":"application/json"})))["result"],16)
TOPIC="0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
for a in range(now-5000*3, now, 5000):
    body={"jsonrpc":"2.0","id":1,"method":"eth_getLogs","params":[{"fromBlock":hex(a),"toBlock":hex(a+4999),"topics":[TOPIC,None,"0x"+"0"*24+addr[2:]}]}
    r=json.load(urllib.request.urlopen(urllib.request.Request(rpc,data=json.dumps(body).encode(),headers={"content-type":"application/json"}))).get("result") or []
    for l in r: print("masuk", l["transactionHash"], l["topics"][1][-40:], int(l["data"],16))
PY
```
5. Klasifikasikan lawan transaksi: kontrak (kode ≠ `0x`) atau EOA, dan tandai bila kontrak itu delegate/router.
```bash
curl -s -X POST "$RPC" -H 'content-type: application/json' -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"eth_getCode\",\"params\":[\"<lawan>\",\"latest\"]}" | head -c 80
```
6. Susun garis waktu: blok, arah (masuk/keluar), nilai, lawan, metode. Urutkan naik blok.
7. Simpulkan satu paragraf + tabel; sebut blok acuan sehingga bisa diulang orang lain.

## Kriteria selesai

- Ada garis waktu dengan nomor blok dan tx hash, bukan ringkasan tanpa rujukan.
- Setiap klaim "pembayar" menunjuk field log (topic1), bukan `tx.from`.
- Alamat lawan sudah diklasifikasi kode/EOA.
- Angka total (jumlah tx, nilai) dihitung dari baris yang tercetak, bukan dikira.

## Jebakan

- `tx.from` = relay/fasilitator pada transaksi ber-x402 atau meta-tx; pembeli sesungguhnya ada di topic1.
- ERC-4337: `tx.from`/`tx.origin` adalah bundler, paymaster hanya membayar gas — pelaku ada di smart account atau `to` internal call, bukan di field top-level.
- `eth_getLogs` rentang besar (ratusan ribu blok) dibalas `[]` tanpa galat — selalu potong 5.000 blok.
- Saldo native dan token berbeda satuan; jangan menjumlahkan keduanya.
- Proxy/delegate memakai `delegatecall`; `to` bisa penyapu, bukan pemilik dana.
- RPC publik bisa memangkas log lama — catat URL RPC di laporan agar bisa diperiksa ulang.

## Verifikasi

- Jalankan `eth_chainId` dan `eth_blockNumber`; keduanya harus menjawab sebelum trace dianggap sah.
- Ambil satu tx yang sama dua kali; hash dan blok harus identik.
- Uji kasus salah: pakai alamat tanpa riwayat → harus keluar 0 baris, bukan galat.
- Catat RPC, rentang blok, dan hitungan baris di laporan (3 baris) sebelum menyebut selesai.

## Rujukan

- `references/log-dan-topik.md` — topic0 umum dan arti tiap posisi.
- `provenance.md` — sumber (rafaelescrich/hermes-web3-skills, onchain-analysis) dan perubahan.

## Sumber diperiksa

- `https://docs.etherscan.io/api-reference/endpoint/txlistinternal` — endpoint `module=account&action=txlistinternal` menerima `address`, `startblock`, `endblock`, `page`, `offset`, `sort`; `status: "0"` bisa berarti permintaan sah tanpa record, bukan hanya galat (dibuka 2026-12-21).
- `https://dialectica.xyz/wiki/erc-4337-indexing-and-attribution` — pada ERC-4337 bundler adalah `tx.origin`/`tx.from` dan tidak boleh dikreditkan; smart account (atau `to` internal call / `sender` event) yang jadi pelaku; paymaster hanya penyandang gas (dibuka 2026-12-21).
