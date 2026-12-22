# Bounty "Smallest code" (make.fun): ukuran = MODEL, bukan jumlah byte

Diukur pada build 2026-12-14 (`u-bryanphan-tiny-rle-shortest-node-22-run-length-a7ee009e`,
entri commit `78a244a`, hasil gate `317.371 bytes compressed, 576 bytes over 4 files`).

## 1. Metriknya

`compressedSizeMilli` (harness `sim/size-model.ts`): satu coder context-mixing (kelas PAQ)
membaca **path + byte 0 + isi berkas + byte 0** untuk setiap berkas yang dihitung, urut path,
lalu ditambah **1000 mili (1 byte) PER BERKAS**. Kartu yang bisa dilihat sendiri:

```bash
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --worktree   # "N bytes compressed ... over K files"
```

Baca angka itu, **jangan** pakai `wc -c` sebagai patokan. Contoh nyata: sebuah versi 184 byte
menghasilkan 351,2 compressed, sedangkan versi 188 byte menghasilkan 346,9 — golf dan
yang-dinilai-model tidak sejalan.

## 2. Berkas yang ikut dihitung (tidak ada starter di bounty kode bersponsor)

`grader/size.ts` hanya membebaskan berkas di bawah `starter/` kit-nya; bounty kode bersponsor
punya `starter/` kosong, jadi **LICENSE dan `.makefun/freshness.json` ikut dihitung**.

| Perlakuan | Efek terukur |
|---|---|
| LICENSE 1131 byte (teks MIT penuh) → satu baris `SPDX-License-Identifier: MIT` (28 B) | −22,4 byte |
| tambah baris copyright di LICENSE | −8,6 byte bila dibuang |
| `TITLE.txt` 24 byte | 16,4 byte (1 byte/berkas + path + isi) — buang bila RULES tidak memintanya |

`license_osi` tetap **pass** dengan LICENSE satu baris: "a source bundle's licence is read from
its root LICENSE alone, which must carry a line SPDX-License-Identifier: <id>".

## 3. Model menghargai kode yang "terduga", bukan yang terpendek

Papan hasil sweep (semua 3/3 lulus contoh, jumlah byte mentah vs compressed):

| varian | raw | compressed |
|---|---|---|
| `(m,c)=>m.length+c` + `p.slice(0,-2)+'out'` (CJS `require`) | 188 B | 325,4 |
| alternasi satu-regex `/(^\d+\n)|(.)\2*/g` | 184 B | 351,2 |
| `import f from'fs'` (ESM, tanpa spasi) + `m=>m.length+m[0]` + `p.replace(/in$/,'out')`, tanpa newline akhir | 194 B | **317,4** |

Primer model memuat teks lisensi MIT dan idiom kode umum, sehingga `import f from'fs'` mengalahkan
`const f=require('fs')` (~5 byte) walau 3 byte lebih panjang. **Selalu urutkan kandidat dengan
angka terukur**, jangan dengan jumlah karakter.

## 4. Kerangka program yang lulus (RLE baris huruf besar)

```js
import f from'fs'
const p=f.readdirSync('/input')[0]
f.writeFileSync('/output/'+p.replace(/in$/,'out'),f.readFileSync('/input/'+p,'utf8').replace(/(.)\1*/g,m=>m.length+m[0]).replace(/\d+\n/,''))
```

- `p` = `readdirSync('/input')[0]` (satu-satunya berkas); keluarannya `<id>.out`.
- Baris ke-1 (T) **tidak perlu dibaca**: `.replace(/\d+\n/,'')` membuangnya setelah pengkodean.
- Pengkodean **seluruh teks sekaligus** aman karena `.` tidak pernah cocok dengan `\n`: baris baru
  lewat begitu saja dan satu run tidak pernah menyeberang baris.
- Waktu bukan kendala: 100 baris × 10.000 huruf selesai 152 ms lokal (cap 5 s), dan grade-local
  tidak menandai `wall_budget_over_half`.

## 5. Jebakan yang menggigit

- **Nomor grup berubah saat alternasi ditambah.** `/(.)\1*/g` → `/(^\d+\n)|(.)\1*/g` membuat `\1`
  menunjuk grup baris-T, sehingga tiap huruf ter-encode `1X`. Pakai `\2` (atau grup non-capturing),
  dan uji dengan fuzz — contoh publik bisa lolos kalau semua barisnya satu run.
- **Fuzz wajib punya referensi independen**: bangun tiap baris dari daftar run-nya (jawaban diketahui
  dari konstruksi), bukan dari meng-encode teks jadi. Bentuk uji: satu huruf · 10.000 Z · panjang run
  1/2/8-11/99-101/127-129/255-257/511-512/999-1001/4095-4096/9999 · semua run = 1 huruf · A..Z ·
  100 baris huruf sama · baris bersambung huruf akhir→awal · 100×10.000 random (run 1-20, 1-3000).
- **Repo harus punya ref `submission`.** Intake source bundle menuntut bundle itu **menamai
  refs/heads/submission** di commit entri dan membawa riwayat lengkap tanpa prerequisite:
  `git branch -f submission HEAD` lalu `git bundle create x.bundle refs/heads/submission` dan
  `git bundle verify`. Commit root harus memuat **hanya** `.makefun/freshness.json` (`freshness_shape`).
- **`grade-local` menilai COMMIT.** Tanpa `--worktree` ia membaca commit terakhir; perubahannya
  belum di-commit = "the snapshot has no main.ts".
