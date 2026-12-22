---
name: crypto-ops
description: "Operasi multi-chain: wallet fleet dan porting bot."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, wallet, hd-wallet, multichain, bot-porting]
triggers: ["wallet fleet", "HD wallet", "port bot ke Solana", "sweep multi-chain", "mnemonic"]
dependencies: [python3, nodejs, foundry, ethers, solders, rpc-failover]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal]
---

# Crypto Ops — wallets, bots & integrasi chain

Kelas payung untuk tooling multi-chain pengguna. Dua sub-kelas:

- **A. HD Wallet Fleets** — generate, monitor, auto-distribute dana lintas EVM/Solana/Bitcoin; opsional pipeline Tornado Cash.
- **B. Trading/Sniper Bot Porting** — port bot antar chain (EVM↔Solana), integrasi 9router LLM + listener Telegram.

Detail penuh tiap sub-kelas: `references/crypto-wallet-fleet.md` dan `references/crypto-bot-porting.md`.

## When to use

- wallet fleet / HD wallet / mnemonic / slave-master wallet / auto-distribute / balance monitor.
- port bot ke Solana / migrasi EVM↔Solana / sniper bot / deteksi CA / swap Jupiter.
- multi-chain balance sweep / fund recovery / RPC failover.
- bot kripto yang memakai 9router LLM, listener Telegram, atau `.env` Hermes.

Bukan untuk: trading berleverage (`futures-*`), audit kontrak (`onchain-security-toolkit`), atau cek keamanan satu token SPL (`solana-token-safety-check`).

## Langkah kerja

1. Tentukan sub-kelas: wallet fleet (A) atau porting bot (B).
2. Verifikasi derivasi alamat (dua famili Solana di bawah) sebelum sweep/distribusi.
3. Jalankan `dry-run`, periksa rencana, baru mode nyata.
4. Simpan bukti (alamat, tx hash, saldo) dan pastikan tidak ada rahasia di log.

## Shared Hermes Integration

- **9router LLM gateway:** `http://127.0.0.1:20128/v1`, OpenAI-compatible, key `9router`, model `try` (auto-route) atau spesifik; protocol harus `openai`, jangan `anthropic`.
- **`.env` precedence:** `.env` proyek menang atas `.env` Hermes (`load_dotenv(HERMES_ENV)` dimuat dulu, tanpa override). Variabel Hermes yang bisa dipakai bot: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS` (ID pertama = admin), `TG_API_ID`/`TG_API_HASH` (bisa tidak ada — terima nilai dari operator sebagai default config).
- **Never expose keys:** kunci wallet, catatan, mnemonic tidak pernah di log, chat, atau repo.

## Shared Windows Python Execution

- Preferensi: `uv run --python .venv/Scripts/python.exe <script>` — menghindari crash null-char lifecycle-guard.
- Bila guard tetap memblokir: `execute_code` → `terminal("pip install <pkg>")` + skrip inline.
- `python` di PATH adalah stub Windows Store yang rusak — jangan dipakai langsung.

## A. HD Wallet Fleets

- **Struktur:** 1 main + 9 slave, satu mnemonic. BIP44 EVM `m/44'/60'/0'/0/i`, Bitcoin BIP84 `m/84'/0'/0'/0/i` (P2WPKH), Solana: lihat catatan derivasi di bawah.
- **Command:** `generate_wallets.py` → `fleet_engine.py balance|dry-run|distribute|daemon` (selalu `dry-run` dulu pada setup baru).
- **Tornado Cash (EVM saja):** auto-deposit ke pool + withdrawal dua mode (ZK proof self-service via **snarkjs 0.1.x lama** — 0.7.x tidak bisa membaca proving key legacy — dengan fallback relayer). Catatan withdrawal adalah SATU-SATUNYA jalan dana kembali; jangan hilangkan `notes/`. Masalah pembacaan proving key lama didokumentasikan di `github.com/nkrishang/tornado-cash-rebuilt/issues/3`.
- Detail + quirk + setup tool: `references/crypto-wallet-fleet.md`; Tornado: `references/tornado-cash.md`, `references/zk-proof-troubleshooting.md`.

### Derivasi kunci: dua famili yang tidak sama

- **Solana standar (seed langsung):** alamak `Keypair.from_seed_phrase_and_passphrase(mnemonic, "")` (solders) atau `seed.subarray(0,32)` → `Keypair.fromSeed` — derivasi default dompet Solana, tanpa path BIP44. Sumber: `solana.com/developers/cookbook/wallets/restore-from-mnemonic`.
- **Path BIP44/SLIP-10:** `m/44'/501'/<account>'/0'` dipakai dompet yang memakai path (Phantom-style, perlu `ed25519-hd-key`/SLIP-10). `501` = Solana di SLIP-44; `60` = Ether; `0` = Bitcoin; `84` = tujuan BIP84. Sumber: `bip39.com/learn/standards/derivation-paths`.
- **Tiga alamat dari satu mnemonic — hafalkan bedanya** (devrels.xyz, Mei 2026): Phantom/Solflare/Backpack `m/44'/501'/0'/0'` (4 level), Ledger Solana app `m/44'/501'/0'` (3 level, satu lebih sedikit), `solana-keygen` memakai byte seed mentah tanpa path. Semua level Solana **hardened** (SLIP-10 memaksa hardened-only untuk ed25519). Ini penyebab bug klasik "seed Phantom diimpor ke Solflare jadi alamat lain": pilih path yang sama secara eksplisit saat impor.
- **Aturan:** jangan mencampur keduanya. Sebelum sweep, buktikan alamat hasil derivasi sama dengan alamat yang diharapkan (`Account.from_key(pk).address` untuk EVM, pubkey base58 untuk Solana); kalau beda, ganti metode, jangan lanjut.

## B. Bot porting & pitfall

- Port bot EVM→Solana: ganti signer, konversi satuan (lamports vs wei), dan pastikan instruksi Jupiter/SPL dibangun dengan ATA yang benar. Detail: `references/solana-bot-migration.md`, `references/shared-chain-library-quirks-read-first-most-.md`.
- RPC wajib failover; jangan hardcode satu endpoint. Endpoint ber-kredensial bisa menaruh token di jalur URL/header — tambal helper header di semua jalur baca dan tulis.
- Kredensial RPC/API: `references/kredensial-rpc-api-key-token-endpoint-jangan.md`.

## Pitfalls (cross-cutting)

- Wallet Solana baru tidak punya apa-apa untuk diklaim (tidak ada akun SPL, tidak ada rent) — "generate → scan → claim" mustahil (`references/solana-address-mechanics.md`).
- Mekanika alamat EVM / CREATE2 / ghost address: `references/evm-address-mechanics.md`.
- Selalu dry-run; verifikasi alamat tujuan sebelum sweep; jangan pernah memakai alamat pribadi sebagai tujuan uji.
- Komunikasi ke operator: langsung, teknis, tanpa basa-basi, tanpa hasil karangan, Bahasa Indonesia.

## Contoh

```bash
python3 generate_wallets.py --chain evm --count 9 --out wallets.json
python3 fleet_engine.py dry-run --config wallets.json --threshold 0.05
# cek derivasi Solana cocok
python3 - <<'PY'
from solders.keypair import Keypair
print(Keypair.from_seed_phrase_and_passphrase(open('.mnemonic').read().strip(), '').pubkey())
PY
```

## Edge case

- Mnemonic dengan passphrase berbeda → alamat berbeda; simpan passphrase terpisah dan jangan menebak.
- RPC utama 429/timeout → failover, catat endpoint yang gagal; jangan ulangi loop tanpa backoff.
- Token non-standar (fee-on-transfer, rebasing) → saldo terbaca bisa beda dari jumlah terkirim; sweep per nominal kecil dulu.
- Jaringan dengan gas token berbeda (mis. BNB vs ETH) → distribusi hanya untuk token yang dipakai chain.

## Guardrail

- Jangan pernah mencetak seed/mnemonic/private key ke chat, log, atau repo; berkas kunci mode 0600.
- Hanya dana dan wallet milik operator. Jangan menyapu alamat yang bukan milik operator.
- Jangan menyarankan pemakaian Tornado atau mixer lain untuk menyembunyikan asal dana; itu keputusan legal operator, dan jelaskan risikonya.
- Setiap transfer nyata diawali dry-run dan konfirmasi operator.

## Kriteria selesai

- [ ] Alamat hasil derivasi diverifikasi cocok sebelum sweep/distribusi.
- [ ] `dry-run` mencetak rencana jumlah dan tujuan; baru kemudian mode nyata.
- [ ] Failover RPC terbukti (endpoint mati → endpoint cadangan menjawab).
- [ ] Tidak ada rahasia di output mana pun.

## Sumber

- `https://devrels.xyz/articles/solana-derivation-paths` — Phantom `m/44'/501'/0'/0'`, Ledger `m/44'/501'/0'`, `solana-keygen` seed mentah, hardened-only SLIP-10.
- `https://kevinheavey.github.io/solders/tutorials/keypairs.html` — `Keypair.from_seed_phrase_and_passphrase` / `from_seed`.
- `https://solana.com/developers/cookbook/wallets/restore-from-mnemonic` — resep restore resmi.
