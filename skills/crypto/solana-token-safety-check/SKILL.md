---
name: solana-token-safety-check
description: "Cek keamanan token SPL langsung lewat RPC."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, solana, spl-token, token-2022, rpc, due-diligence]
triggers: ["cek keamanan token SPL", "mint authority masih aktif", "token 2022 extension", "audit token on-chain", "freeze authority"]
dependencies: [python3, solana-rpc, curl]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal]
---

# Cek keamanan token SPL langsung dari RPC

## When to use

- Sebuah koin lolos gerbang/skoring panel dan perlu diperiksa **di chain**, bukan dari skor panel atau grafik harga.
- Skor panel bilang "grafik sehat" tetapi ada kecurigaan kepemilikan/otoritas mint.
- Butuh bukti yang bisa dikutip ke operator: alamat otoritas, program token, ekstensi, konsentrasi holder.
- Tidak mau bergantung pada API pihak ketiga (GMGN, DexScreener) untuk pertanyaan "apakah token ini bisa dicetak/dibekukan".

Bukan untuk: menilai token lewat API komersial GMGN (`hx-m-gmgn-trading`), membuktikan exploit/celah program (`solana-exploit-hunt`), atau menilai kualitas grafik/narasi (`pumpfun-new-coin-sniper`).

## Langkah kerja

1. Uji sambungan (`getSlot`) dan pastikan RPC yang dipakai mendukung metode holder (lihat batas di bawah).
2. Ambil `getAccountInfo` jsonParsed: `mintAuthority`, `freezeAuthority`, `value.owner`, `extensions[]`.
3. Ambil `getTokenLargestAccounts` → hitung top1/top10 terhadap suplai; kalau 429 metode, ganti RPC.
4. Ambil `getSignaturesForAddress` (limit 100) → aktivitas terakhir.
5. Tetapkan kelas risiko per temuan (bagian 3), tulis laporan (bagian 4), kirim ke DM operator sebelum grup.

## 1. Sambungan RPC (batas nyata, bukan teori)

RPC berbayar menaruh token di **jalur URL** (QuickNode) atau di **header** (`x-api-key`, Tatum). Kunci disimpan mode 0600 dan dibaca dari berkas, tidak pernah ditulis di skrip atau chat.

```
Tatum  : POST https://solana-mainnet.gateway.tatum.io   header x-api-key: <kunci>
Gratis : https://solana-rpc.publicnode.com · https://api.mainnet-beta.solana.com
```

**Batas metode, bukan batas laju.** Endpoint publik mainnet/devnet/testnet **mematikan** `getTokenLargestAccounts`: jawabannya selalu HTTP `429` "Too many requests for a specific RPC call", dan menunggu **tidak** membersihkannya. Kalau holder muncul 429 padahal `getSlot` jalan, pindah ke provider berbayar atau validator lokal (`solana-test-validator`, Surfpool `--offline`); jangan disimpulkan "RPC mati" atau "token tidak punya holder". Sumber: docs Solana `getTokenLargestAccounts`.

**Uji dulu sebelum dipakai massal:** `getSlot` harus mengembalikan angka. Probe tanpa token pada endpoint QuickNode membalas `000`/`401` dan itu **bukan** bukti layanan mati — endpoint-nya memang butuh token di jalur URL.

**Mengganti penyedia di dalam bot yang sudah jalan menuntut tambalan di KODE pemanggil, bukan cuma setelan.** Bot yang selama ini hanya `requests.post(url, json=...)` akan membalas `401` untuk semua metode begitu URL diganti ke penyedia ber-header (Tatum) — saldo terbaca 0, blockhash gagal, tx tidak terkirim — padahal `curl` dengan header berhasil. Tambal satu helper header per-host di SEMUA jalur (baca saldo dan kirim transaksi sering di modul berbeda), lalu buktikan lewat modul bot dengan venv-nya. Prosedur lengkap: skill `pm2-bot-ecosystem` → "Endpoint ber-kredensial di jalur URL".

## 2. Enam pemeriksaan (semua wajib untuk satu koin)

| # | Metode | Yang dibaca | Arti |
|---|---|---|---|
| 1 | `getAccountInfo(<mint>, {encoding: jsonParsed})` | `parsed.info.mintAuthority` | masih ada → dev bisa cetak token baru |
| 2 | sama | `parsed.info.freezeAuthority` | masih ada → akun holder bisa dibekukan |
| 3 | sama | `value.owner` | `Tokenkeg…` (SPL klasik) vs `Tokenz…` (Token-2022) |
| 4 | sama | `parsed.info.extensions[].extension` | `transferFee` / `transferHook` / `permanentDelegate` |
| 5 | `getTokenLargestAccounts(<mint>)` | `uiAmountString` per akun | konsentrasi top1/top10 terhadap suplai |
| 6 | `getSignaturesForAddress(<mint>, {limit:100})` | jumlah + `blockTime` terbaru | masih ada aktivitas, bukan koin mati |

`getTokenLargestAccounts` mengembalikan **20 akun token terbesar** (bukan 20 pemilik: satu pemilik bisa punya beberapa akun). Jumlahkan persentase terhadap `supply`; kalau top20 < 100% sisanya "holder lain" dan jangan disebut sebagai total pemilik.

Modul siap pakai: `scripts/token_deep.py` — `python3 scripts/token_deep.py <mint>` mencetak JSON + ringkasan teks. Pakai fungsinya (`deep()`, `ringkas_txt()`) dari notifier/panel, jangan menyalin query-nya.

## 3. Kelas risiko (pakai satu label per temuan)

| Kelas | Pemicu | Dampak |
|---|---|---|
| Kritis | `mintAuthority` aktif / `permanentDelegate` ada / `transferHook` bisa memblokir jual | dev bisa cetak, tarik paksa, atau membuat holder tidak bisa jual |
| Tinggi | `freezeAuthority` aktif; top1 ≥ 60% atau top10 ≥ 90% | akun bisa dibekukan; satu wallet mengendalikan harga |
| Sedang | `transferFee` > 0; top1 25–60% atau top10 60–90% | potongan diam-diam tiap transfer; jual besar menggeser harga |
| Rendah | tanpa ekstensi berbahaya, top10 < 60%, ada aktivitas 7 hari | risiko pasar tetap ada, bukan risiko kontrak |

`permanentDelegate` (Token-2022) memungkinkan satu otoritas mentransfer/membakar token dari akun mana pun; `transferHook` dipanggil di setiap transfer dan bisa mengembalikan error untuk memblokir. Keduanya fitur sah — nilainya risiko, bukan otomatis "scam". Dokumen: `solana.com/developers/migrate-to-solana/erc3643` dan `docs/tokens/extensions`.

## 4. Bentuk laporan ke operator / grup

Ringkas, satu blok per koin, memuat: program · desimal · suplai · status mint/freeze ("dicabut (aman)" vs "MASIH AKTIF") · top1/top10% · jumlah transaksi terakhir · daftar ekstensi · baris RISIKO (atau "tidak ada temuan berbahaya"). Gulirkan hasil ke berkas JSON (`deep_hasil.json`) supaya panel web bisa menampilkan tanpa memanggil RPC lagi:

```json
{"<mint>": {"ts": 0, "simbol": "", "risiko": [], "top1_pct": 21.6, "top10_pct": 43.3,
             "mint_authority": false, "freeze_authority": false, "program": "Token-2022", "teks": "…"}}
```

Uji format dengan mengirim contoh ke **DM operator**, bukan ke grup; grup hanya menerima temuan nyata.

### Kelas visual + nilai (yang dipakai di notif grup)

Setiap item diberi SATU kelas ber-emoji: `🟢 SEHAT` (nilai ≥72 dan tanpa temuan on-chain) · `🟠 LUMAYAN` (55–71) · `🟡 STANDAR` (38–54) · `🔴 BAHAYA` (<38 atau ada temuan keras). Nilai 0–100 dihitung dari bobot tetap: otoritas mint/freeze aktif (−30/−25), `top1 ≥ 60%` (−22) atau `≥ 25%` (−8), `top10 ≥ 90%` (−18) atau `≥ 60%` (−6), `transferHook`/`permanentDelegate` (−15), tiap syarat panel yang gagal (−3, lolos semua +8), skor panel, rasio audit, bentuk grafik (SEHAT +8 · SPIKE/FADE −12), penanda bahaya (−30). Dua aturan tampilan: **(1) urutkan yang terbaik di atas**; **(2) Telegram tidak punya warna teks** — sertakan satu baris legenda kelas di ekor pesan dan cantumkan komposisi mutu (mis. `🟢 0 · 🟠 0 · 🟡 0 · 🔴 2`) di ringkasan berkala.

## Contoh

```bash
# uji sambungan dulu: harus angka, bukan 401
curl -s -X POST "$RPC" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"getSlot"}' | jq .result

# mint authority / freeze authority / ekstensi
curl -s -X POST "$RPC" -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"getAccountInfo","params":["<mint>",{"encoding":"jsonParsed"}]}' \
  | jq '.result.value | {owner, info: .data.parsed.info | {mintAuthority, freezeAuthority, extensions: [.extensions[]?.extension]}}'

# 20 akun token terbesar (butuh RPC berbayar / validator lokal)
curl -s -X POST "$RPC" -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"getTokenLargestAccounts","params":["<mint>"]}' \
  | jq '.result.value | map({uiAmountString})'

python3 scripts/token_deep.py <mint>
```

## Edge case

- `getTokenLargestAccounts` 429 di endpoint publik → batas metode; ganti RPC, jangan retry berulang.
- `mintAuthority` sudah `null` tetapi `permanentDelegate` ada → token tetap bisa ditarik paksa; lihat ekstensi, bukan cuma authority.
- `extensions` kosong pada `Tokenkeg…` bukan berarti aman: cek juga holder dan likuiditas.
- Supply di `jsonParsed` bisa berbeda dari penjumlahan top20 karena pembulatan `uiAmountString`; pakai `uiAmount` untuk hitungan persen.
- Koin yang baru dibuat (<1 jam) sering belum punya 100 transaksi → aktivitas rendah bukan bukti mati.
- Label `owner` bisa `Tokenz…` dengan `transferFee` 0%: tetap catat ekstensinya.

## Guardrail

- Hanya baca; tidak ada instruksi transaksi di skill ini. Jangan pernah menandatangani swap dari hasil pemeriksaan.
- Jangan sebut "aman" — sebut "tidak ada temuan berbahaya per <waktu>, ini yang belum terlihat".
- Kunci RPC tidak masuk ke repo, log, atau chat; mode 0600.
- Angka holder/top1 wajib dari satu snapshot yang sama; jangan campur RPC berbeda tanpa menyebut waktunya.

## Kriteria selesai

- Enam pemeriksaan dijalankan untuk mint yang diminta, atau yang gagal disebut alasannya (mis. 429 metode).
- Laporan memuat angka + waktu + sumber RPC; label kelas risiko pasang.
- Tidak ada klaim "aman" dan tidak ada angka yang dikarang saat RPC tidak menjawab.

## Referensi

- `scripts/token_deep.py` — modul probe + ringkasan (`deep(mint)` / `ringkas_txt(hasil)`).
- `references/sumber-harga-saat-api-memblokir.md` — rantai sumber harga saat API publik memblokir IP VPS + jebakan satuan lamports/raw yang membuat mcap salah 850×.
- `references/3-ambang-yang-dipakai-dan-alasannya.md` — ambang yang dipakai (dan alasannya).
- `references/4-pitfall.md` — daftar pitfall lapangan.
- Penilaian berbasis API komersial: `hx-m-gmgn-trading`.
