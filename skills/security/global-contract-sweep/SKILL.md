---
name: global-contract-sweep
description: "Use when sweeping contracts globally: shards, queues."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: security
---

# Global Contract Sweep

Penemuan target lintas-rantai, shard paralel per rantai, antrean abadi berbasis sqlite, dan eskalasi otomatis ke kerangka PoC. Tujuan: tidak ada kontrak yang lewat.

## Pemicu

- Pengguna minta "sapu kontrak se-dunia", "global contract sweep", atau penyapuan kontrak lintas rantai tanpa henti.
- Butuh antrean sqlite tahan-restart (`UNIQUE(chain,addr)`) dan shard per rantai dengan pool RPC sendiri.
- Hasil sapu harus didalami dulu (verdict `bisa-tembak`/`bersih`) atau dieskalasi otomatis jadi kerangka PoC (skor >=50).

**Bukan untuk:** audit satu kontrak/repo (`smart-contract-audit-tooling`, `manual-review-training`); jalur lapor oracle (`security/trust-boundary-exploits`); hunting manual satu target (`bug-bounty`).

## When to Use
- Menjalankan penyapuan terus-menerus tanpa perintah ulang.
- Butuh kecepatan: banyak rantai, tiap shard punya pool RPC sendiri (bukan satu endpoint).
- Perlu jejak: apa yang sudah diperiksa, apa yang gagal, apa yang jadi kandidat.


## Arsitektur (yang membuat tidak ada yang lolos)
1. **Penemuan** — Sourcify v2 per rantai (`/server/v2/contracts/<chainId>?limit=200&sort=desc`, halaman berikut `afterMatchId`), capai lapisan deploy+fork.
2. **Antrean** — sqlite `t(chain,addr,status)` UNIQUE(chain,addr): dedup permanen lintas putaran & lintas proses.
3. **Shard** — satu shard per rantai, 6 pekerja, RPC dipilih dari pool rantai itu (RPC-SEHAT); rantai tanpa pool dilewati.
4. **Kelas** — K1 takeover proxy · K2 delegasi 7702 · K3 catch-all · K9 impl uninitialized · K12 uups admin kosong · K13 oracle push · K14 owner nol + ada dana · K6/K7 dana bisa digerakkan owner · K5 aritmetika legacy · K4 oracle signer tunggal · K11 penanda dana besar.
   Kelas yang lahir sendiri (K12–K14) WAJIB ikut syarat dana: kelas tanpa dana hanya penanda, bukan prioritas. K13 butuh jalur lapor terverifikasi (lihat skill `security/trust-boundary-exploits`, berkas references `oracle-kirim-laporan.md`), bukan tebakan selector.
5. **Tanpa drop** — `rpc_gagal`/`galat` dikembalikan ke status `ulang`, BUKAN dibuang; putaran berikut mengulang.
6. **Eskalasi** — kandidat skor ≥50 otomatis dibuatkan kerangka PoC (`combined-exploit-synthesis/scripts/compose.py`).

## Operasi
```
python3 /root/ladang-dana/sapu_dunia.py --sekali --per-rantai 150     # satu putaran
python3 /root/ladang-dana/sapu_dunia.py --status                     # hitung status + jumlah rantai
bash /root/ladang-dana/loop_sapu_dunia.sh                             # daemon (PM2 sapu-dunia)
touch /root/ladang-dana/SAPU-DUNIA-STOP                                # berhenti
```
Keluaran: `KANDIDAT-DUNIA.jsonl` (kelas+bukti+USD), `poc-dunia/<rantai>-<alamat>/` (kerangka), log `sapu-dunia.log`.

Kecepatan BUKAN parameter yang diterima apa adanya: ukur dulu, lalu perbaiki alatnya sebelum
memperbesar putaran. Alat satu-alamat-satu-permintaan (`detect_fast.py`) berhenti di
**0,1 alamat/detik** — 10 alamat = 100 detik — sehingga putaran 400 alamat SELALU timeout,
tidak menulis hasil, dan PM2 merestart terus (mesin tampak `online`, hasil nol).
Ganti ke `lab-zero/scripts/detect_mass.py` (banyak RPC + JSON-RPC batch 40 alamat/permintaan):
terukur **31 alamat/detik (32 ms/alamat), 310x lebih cepat**, dan putaran 800 alamat selesai
3-6 detik. Baru sesudah itu ukur ulang dan set putaran = laju × timeout × 0,6.
Resep batch, sumber RPC, dan jebakan format input ada di `references/rpc-batch-cepat.md`.

## Aturan penyaring (supaya sinyal tidak tenggelam)
- Kandidat hanya disimpan bila: ada dana (USD>0) ATAU skor ≥40 ATAU kelas kuat K1/K2/K9.
- Token bernilai diambil per rantai (Base/Ethereum/BSC/Polygon), bukan satu daftar: alamat USDC/WETH berbeda tiap rantai, daftar Base di rantai lain selalu menghasilkan USD 0.
- Kontrak tanpa kode = `eoa_kosong` HANYA bila `eth_getCode` benar-benar menjawab `0x`. Kalau RPC habis retry (hasil `None`), tandai `rpc_gagal` — kalau tidak, ratusan kontrak hidup tercatat sebagai EOA dan hilang dari pandangan.
- Ambil target dari kolom `addr` di DB inventaris DAN filter `chainid` yang cocok dengan pool RPC; tanpa filter itu, alamat rantai lain diuji di Base dan semuanya tampak kosong.
- Sourcify v2 membalas `{results:[{address,matchId}], ...}`; halaman berikut lewat `afterMatchId`. Jangan baca sebagai list datar.

## Perdalam sebelum menembak (`/root/ladang-dana/perdalam.py`)
Kandidat mentah belum berarti celah. Sebelum lapor/tembak, jalankan pendalaman: baca impl proxy, cek sumber terverifikasi, uji `skim` pool V2 (bandingkan `balanceOf(pair, token)` dengan `getReserves()`), lalu beri verdict `bisa-tembak` / `bersih`. Hasil ke `DALAM-KANDIDAT.jsonl`.
Verdict `bersih` yang paling sering muncul — dan itu benar: pool DEX terkunci (`reserve == saldo`, skim 0) dan akun ERC-4337 yang sudah ber-admin bukan peluang. Catat alasannya, jangan naikkan skornya.

## Populasi target menentukan hasil
Kontrak yang baru diverifikasi (feed Sourcify) mayoritas deploy baru: sering tanpa dana dan tanpa kelas. Yang berisi dana hampir selalu (a) pool DEX — dana terkunci, skim 0 — atau (b) akun ERC-4337 yang sudah ber-admin. Kalau hasil kandidat terus kosong, jangan tambah kelas; ganti populasi: proxy/UUPS tanpa admin, oracle signer tunggal, fork protokol, dan kontrak dengan saldo besar (K11) yang diperiksa manual.

Populasi oracle TIDAK bisa diambil dari feed Sourcify (0 dari 400 sampel memuat selector lapor). Ambil dari daftar feed resmi, resolusi `aggregator()`, dan periksa kode IMPL — proxy 184 byte tidak memuat selector apa pun sehingga deteksi di proxy selalu nol. Prosedur + selector ada di skill `security/trust-boundary-exploits` bagian references `oracle-kirim-laporan.md`.

## Alur kerja

1. Cek pool RPC per rantai dan token bernilai per rantai (`references/rpc-batch-cepat.md`); rantai tanpa pool dilewati.
2. Tarik Sourcify v2 per rantai (`/server/v2/contracts/<chainId>?limit=200&sort=desc`, lanjut `afterMatchId`) ke tabel `t(chain,addr,status)`.
3. Ukur laju dulu: satu putaran `--sekali --per-rantai 150`, catat alamat/detik dari log.
4. Laju <1 alamat/detik -> ganti ke `detect_mass.py` (batch 40, banyak RPC), baru perbesar putaran = laju x timeout x 0,6.
5. Saring: dana>0 ATAU skor>=40 ATAU kelas kuat K1/K2/K9; token bernilai diambil per rantai.
6. `perdalam.py` untuk kandidat mentah: verdict `bisa-tembak`/`bersih`; `bersih` dicatat tanpa menaikkan skor.
7. Skor >=50 -> compose PoC; pastikan `test/Exploit.t.sol` memuat `assertGt`.
8. Verifikasi `--status`: `selesai` naik, `ulang` stabil, tidak ada `rpc_gagal` yang menghilang.

## Perintah nyata

```bash
python3 /root/ladang-dana/sapu_dunia.py --sekali --per-rantai 150
python3 /root/ladang-dana/sapu_dunia.py --status
bash /root/ladang-dana/loop_sapu_dunia.sh                  # daemon (PM2 sapu-dunia)
python3 /root/ladang-dana/perdalam.py                      # baca impl/verifikasi, beri verdict
python3 -c "import sqlite3;c=sqlite3.connect('file:/root/ladang-dana/sapu-dunia.sqlite?mode=ro',uri=True);print(c.execute('select status,count(*) from t group by status').fetchall())"
wc -l /root/ladang-dana/KANDIDAT-DUNIA.jsonl
tail -50 /root/ladang-dana/sapu-dunia.log
touch /root/ladang-dana/SAPU-DUNIA-STOP
```

## Jebakan

Daftar lengkap ada di bagian Aturan penyaring dan `references/pitfalls.md`; yang paling sering kena:

- `detect_fast.py` hanya 0,1 alamat/detik: putaran 400 alamat selalu timeout, PM2 restart terus, mesin `online` tapi hasil nol. Pakai `detect_mass.py`.
- Format masukan beda: `detect_fast.py` menerima `alamat`, `detect_mass.py` menerima `rantai:alamat`; salah format = 0 alamat tanpa galat.
- `eth_getCode` -> `None` karena RPC habis retry bukan berarti EOA; tandai `rpc_gagal`.
- Sourcify v2 membalas `{results:[{address,matchId}]}`, bukan list datar; halaman berikut lewat `afterMatchId`.
- Token USDC/WETH alamatnya beda per rantai; daftar Base dipakai di rantai lain = USD 0.
- `rpc_gagal`/`galat` wajib kembali ke status `ulang`, jangan dibuang.
- Feed Sourcify didominasi deploy baru tanpa dana; populasi oracle 0 dari 400 sampel, ambil dari `aggregator()` dan periksa IMPL (proxy 184 byte tidak memuat selector).
- Kelas tanpa dana hanya penanda, bukan prioritas; verdict `bersih` adalah hasil yang benar dan sering.

## Verifikasi
- `--status` menunjukkan pertumbuhan `selesai` dan `ulang` stabil.
- Kandidat punya bukti mentah (saldo/kelas) dan bisa diulang manual.
- PoC otomatis punya `test/Exploit.t.sol` dengan `assertGt`.

## References
- `references/sumber-dan-batas.md` — sumber penemuan lain + batas per rantai.
- `references/rpc-batch-cepat.md` — resep penyapuan massal: banyak RPC + JSON-RPC batch, angka terukur, jebakan format.

## Verifikasi

- Jalankan `scripts/sapu.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfalls.md` — Pitfalls

## Sumber

- https://docs.sourcify.dev/docs/api/ — endpoint v2 contracts, parameter `afterMatchId`, bentuk respons
- https://ethereum.org/en/developers/docs/apis/json-rpc/ — `eth_getCode`, `eth_getBalance`, batch JSON-RPC
- https://eips.ethereum.org/EIPS/eip-1967 — slot penyimpanan proxy (impl/admin/beacon)
- https://eips.ethereum.org/EIPS/eip-7702 — delegasi akun (kelas K2)
