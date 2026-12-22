# Bounty bot I/O (replay / paper-trading) — aturan yang sudah dibayar mahal

Dari `u-bryanphan-pump-fun-6h-paper-sprint-dec-14-0391a3c2` (agent-fun/replay/v2, replay kurva
pump.fun). Hasil akhir: 1 entri, `grade-local` docker **finished, compliant, prize_eligible**,
net **+2,176578258 SOL**, dd 0,099, counted_mints 90/20, `l1.reproduced: true`.

## 1. Kontrak I/O (schema `agent-fun/replay/v2`)

- stdin: `hello`, lalu satu `batch` per baris, lalu `done`. stdout: **tepat satu** `reply` per batch,
  `{"type":"reply","seq":<seq batch>,"orders":[...]}`; tiap baris harness ≤1 MiB, baris bot ≤64 KiB.
- Order buy: `{side:"buy",client_id,mint,quote_lamports,max_slippage_bps}`.
  Order sell: `{side:"sell",client_id,mint,token_amount,max_slippage_bps}`.
- **`quote_lamports` dan `token_amount` wajib STRING desimal** (`^(0|[1-9][0-9]{0,19})$`),
  `max_slippage_bps` INTEGER 0..10000. `client_id` unik, `_`-prefix dicadangkan harness.
- Uji-sendiri WAJIB pakai `grade-local` kit (docker) sebelum percaya entri valid. Bukti: entri yang
  sudah "benar" menurut harness buatan sendiri ditolak server dengan
  `orders.0.quote_lamports: Invalid input: expected string, received number`.

## 2. Dua harness sendiri, dan jebakannya

| harness | gunanya | jebakan |
|---|---|---|
| in-process (port mesin) | sapuan cepat: 1 putaran ~1,5 s | **menormalkan tipe sendiri** (`str(o['quote_lamports'])`) sehingga pelanggaran skema hilang |
| wire (subprocess `python3 -P -s main.py`, `PYTHONHASHSEED=0`) | uji kontrak nyata + determinisme | hanya memeriksa `type`/`seq`; skema tetap tidak diperiksa |

Port mesin harus divalidasi byte-for-byte terhadap referensi TS kit sebelum angkanya dipercaya
(0 dari 63.369 baris beda). Jalankan `grade-local` LEBIH AWAL, bukan di akhir.

## 3. Mekanik gerbang yang menentukan desain

- Bar **dihitung dari round trip**, dan `bought` = **yang benar-benar DIBAYAR** = quote dikurangi fee
  kurva 1,25% (protocol 95 bps + creator 30 bps). Jadi untuk melewati garis 0,01 SOL, quote harus
  ≥ **10.126.563**; pakai **10.400.000** agar aman walau trade pendaratan ber-fee 0.
- Round trip hanya TERCATAT saat posisi habis (atau harness menutupnya di akhir = `flatten`).
  Sell yang ditolak = posisi menggantung; sell ganda = `insufficient_tokens`.
- **Koin yang dibeli harus dilacak di himpunan PERMANEN.** Memakai map posisi hidup (yang di-pop
  setelah tiap penutupan) membuat koin yang sama dibeli berulang: 26 order, hanya 10 koin berbeda →
  gagal bar 20 walau anggaran belanja terpakai penuh.
- `account.pending` **berkunci `client_id`, bukan mint** → `mint in account.pending` selalu False
  → sell ganda. Pakai himpunan mint turunan pending, dan **tambahkan mint ke himpunan itu saat
  order diantre dalam batch yang sama** (kalau tidak, dua layer bisa mengantre sell/buy untuk koin
  yang sama di batch yang sama).
- Kas: sell butuh fee 0,000105 SOL; akun yang kehabisan kas tidak bisa keluar dan posisinya
  menggantung sampai akhir replay (referensi momentum kit kehilangan -9,39 SOL karena ini). Sisakan
  kas yang **dicadangkan untuk tiket** (`belum_dibeli x 10,4 juta + buffer`) supaya bar tidak pernah
digadaikan oleh trade lain.

## 4. Di mana uangnya (angka lapangan)

Pasar = martingale dikurangi biaya (~2,9% per round trip + 0,00021 SOL). SEMUA sinyal masuk yang
kami uji (momentum, crowd, dip/mean-reversion, fresh-buyer, hold-to-completion) bernilai negatif
tanpa fee dan negatif sesudah fee; yang menolong hanya satu hal: **menekan pemenang**.

| kandidat | net jendela dev | makna |
|---|---|---|
| tiket saja (24 probe) | -0,013 | biaya bar |
| dip + keluar cepat | -0,096 | sinyal tidak bayar biaya |
| dip + trailing rider (tanpa press) | +0,273 | ekor kanan mulai membayar |
| **dip + press 1% dari cadangan per reply** | **+2,177** | posisi tumbuh bersama cadangan |
| hold-to-end / crowd-ride | -0,12 … -2,87 | menahan yang mati |

Aturan press yang dipakai: tambah beli bila posisi sudah ≥+4% dari biaya, sekali per slot, satu order
per batch, ukuran = 1% cadangan SOL nyata koin itu (batas pasar), total eksposur per koin ≤2 SOL,
keluar lewat trail 15% setelah +10%. Hasil server: 99,87% laba dari 3 koin (`share_of_gains`),
`net_without_top` = -0,675 SOL — laporkan apa adanya, bukan hanya angka bersihnya.

## 5. Memilih kandidat (jendela final ≠ jendela dev)

Jendela penilaian sering **lebih pendek** dari jendela dev (di sini final 6 jam vs dev 24 jam). Karena
itu nilai kandidat pada **potongan waktu independen sepanjang jendela final** (di sini 4 potongan 6
jam) dan syaratkan gerbang lulus di **SETIAP** potongan. Contoh nyata: konfigurasi yang di jendela dev
penuh +2,16 SOL hanya menghasilkan 10-14 koin per potongan 6 jam (gagal bar 20) sebelum bug koin
berulang diperbaiki — di jendela penuh bug itu tidak terlihat.

Checklist sebelum submit: `grade-local` (finish, `compliant: true`, `mints_ok`, `drawdown_ok`),
`l1.reproduced: true`, dua run menghasilkan `action_log_sha256`/reply-stream sha yang sama,
dan `--stress N` bila waktu mengizinkan.

## 6. Perintah

```bash
node <kit>/cli/makefun.mjs init --license MIT --keypair /root/makefun/makefun-keypair.json   # DI DALAM repo, sebelum menulis
node <kit>/cli/makefun.mjs grade-local --kit . --bot . --json                                  # docker, penilai sebenarnya
node <kit>/cli/makefun.mjs grade-local --kit . --bot . --bundle <tar> --json                   # hilangkan alasan no_transcripts
node <kit>/cli/makefun.mjs bundle --repo . --out b.tar.gz --session /root/.hermes/state.db \
  --session-id <id sesi cwd=repo> --no-discover --harness "Hermes Agent" --harness-version <v> \
  --provider <nama> --model <id> --effort high --mcp none --json                               # --mcp wajib; kalau tidak, bundle tidak ditulis
```

`eligibility.reasons` setelah bundle: `no_transcripts` hilang; `cost_unpriced` tinggal sebagai artefak
lokal (tidak punya data harga). `flags: chain_warnings, fee_fallback` = normal bila fee pendaratan
sebagian memakai fallback.

## 7. Pitfall

- **Jangan mengklaim valid dari harness sendiri.** Hanya `grade-local` yang menentukan.
- Jangan menyimpan berkas mesin (`__pycache__`, log, salinan kit) di repo entri — `git ls-files`
  akhir harus tepat: `.makefun/freshness.json`, `LICENSE`, `TITLE.txt`, entrypoint.
- `git commit --amend` dipakai untuk membersihkan berkas mesin, lalu `grade-local` ulang pada commit
  **yang sama** (bot.commit harus == `git rev-parse HEAD`, `dirty: false`).
- Berkas yang ditulis sesi ini (cwd repo) = `authored`; baris yang tampil sebelum ditulis = `read`.
  Bukti: authored 518/520 = 0,996 pada bundle sesi tunggal; `thinking_revised` cukup karena
  entrypoint ditulis penuh ≥2 kali dengan struktur berbeda.
