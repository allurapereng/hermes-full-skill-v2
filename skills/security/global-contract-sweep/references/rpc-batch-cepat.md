# Sapuan massal cepat: banyak RPC + JSON-RPC batch

Alat satu-alamat-satu-permintaan tidak akan mengejar kolam puluhan ribu alamat.
Yang dipakai: `/root/ladang-dana/lab-zero/scripts/detect_mass.py`.

## Angka terukur (bukan perkiraan)

| Alat | Cara | Laju |
|---|---|---|
| `detect_fast.py` | 1 alamat / 1 permintaan | **0,1 alamat/dtk** (10 alamat = 100 dtk) |
| `detect_mass.py` | batch 40 alamat / permintaan, 24 pekerja, RPC banyak | **31 alamat/dtk** (177 alamat = 5,7 dtk) |

Naik **310x**. Efek di mesin: putaran 800 alamat selesai 3-6 detik; kolam 55.146 alamat turun
~1.600 alamat/menit (perkiraan habis < 30 menit, dari sebelumnya ~6 hari).

## Sumber RPC

Jangan menulis daftar URL di dalam skrip. Pakai inventaris yang sudah diverifikasi:
`/root/ladang-dana/rpc_verified.jsonl` — tiap baris `{url, chain_id, verdict, block, ts_age_s}`,
hanya ambil `verdict == "ok"`, kelompokkan per `chain_id`. Satu kali ukur: 180 entri, ~40 rantai
(eth 12 · base 8 · bsc 7 · arbitrum 3 · optimism 3 · polygon 3 · linea 2 · scroll 3).
Rantai tanpa RPC sehat dilewati dan **dicatat**, bukan dianggap kosong.

Peta nama→chain_id yang dipakai: ethereum/eth 1 · bsc 56 · polygon 137 · arbitrum 42161 ·
base 8453 · optimism 10 · avalanche 43114 · linea 59144 · scroll 534352 · mantle 5000 · zksync 324.

## Kerangka batch (yang penting)

```python
payload = [{"jsonrpc": "2.0", "id": i, "method": "eth_getCode",
            "params": [a, "latest"]} for i, a in enumerate(alamat, start=1)]
req = urllib.request.Request(url, json.dumps(payload).encode(),
                             {"Content-Type": "application/json"})
jawab = json.loads(urllib.request.urlopen(req, timeout=25).read().decode())
```

- Balasan berupa **list**, bukan objek: cocokkan lewat `id` (`id-1` = indeks alamat), jangan
  berharap `result` ada di posisi yang sama.
- `eth_getCode` mengembalikan `0x` untuk EOA; kalau RPC gagal (timeout/429), alamat itu harus
  ditandai `rpc gagal — ulang`, JANGAN dicap EOA.
- Tahap 2 hanya untuk yang berkode: batch `eth_call` `owner()` (`0x8da5cb5b`) dengan pola sama.
- Rotasi RPC + 2-3 percobaan; satu endpoint yang lambat jangan menahan seluruh pekerjaan.

## Jebakan yang sudah menggigit

- `detect_fast.py` mengambil token pertama tiap baris lalu mencocokkan alamat 42 karakter;
  masukan `rantai:alamat` membuatnya memproses **0 alamat tanpa galat**. `detect_mass.py`
  justru butuh `rantai:alamat` (atau alamat polos = ethereum).
- Penanda selesai harus alamat polos: kalau yang ditulis `rantai:alamat`, perbandingan dengan
  daftar sumber tidak pernah cocok dan alamat yang sama dikerjakan ulang tiap putaran.
- `dataSize`/`memcmp` filter hanya untuk akun program; untuk kelas EVM cukup `eth_getCode`.
- Jangan menaikkan putaran sebelum mengukur ulang laju alat baru; putaran yang lebih besar
  hanya menambah risiko timeout, bukan hasil.

## Verifikasi

- Baris akhir alat: `N alamat dalam X dtk = Y alamat/dtk ... K ber-temuan`.
- Bandingkan dua alat pada berkas yang sama (10-50 alamat) sebelum mengganti pemanggil.
- Di log daemon harus muncul baris `sapu: [...] (Z dtk)` tiap putaran; kalau tidak ada baris
  hasil, yang rusak adalah format masukan atau timeout — bukan “sedang bekerja”.
