# Katalog: contoh parameter, gerbang, dan verifikasi pintu

Tantangan 402 yang dilihat katalog/marketplace bukan hanya `accepts[]`. Yang mereka baca dan uji:
`accepts[].extensions.bazaar.info.input.queryParams` (contoh nilai) + `schema` + `outputSchema`.

## Aturan contoh parameter

1. `queryParams` WAJIB berisi nilai NYATA, bukan `"example"`, `"ok"`, atau kosong.
   Marketplace menolak route dengan pesan seperti "Example query looks like a placeholder" atau
   "The example is missing inst, bar, limit, which your route publishes as required".
2. Simpan peta nilai per-slug di satu berkas pusat (contoh: `/etc/x402/contoh-param.json`) dan baca dari
   lib bersama: `slug = basename(SCRIPT_NAME) minus .php`, lalu `$qp[$p] = peta[slug][$p] ?? default[p]`.
3. Endpoint yang punya skema SENDIRI (tidak memakai lib bersama) tetap memakai `"example"` sampai ditambal
   terpisah — periksa satu per satu, jangan asumsikan lib sudah menutup semuanya.
4. Nilai yang mengandung spasi/glob (`*/5 * * * *`, teks panjang) WAJIB di-URL-encode saat dipakai
   membentuk URL uji; tanpa encode, curl melaporkan `HTTP 000` dan endpoint tampak mati padahal hidup.
5. Baca contoh dari tantangan 402 LIVE saat mendaftar, bukan dari berkas katalog lama (`params_valid` bisa
   berbeda dari yang diterbitkan endpoint).

## Gerbang sebelum menyemai (jalankan tiap kali menambah produk)

- `jaga_katalog.py` — periksa semua produk: setiap `queryParams` harus punya nilai nyata; keluar non-zero bila
  ada `example`/`ok`.
- `cek_pintu.py` — bangun URL entri dari `params_valid`, encode tiap nilai, minta HTTP 402 + JSON tantangan
  bersih. Menangkap dua kelas cacat sekaligus: URL rusak dan parameter placeholder.
- Setelah tambah produk/pindah host: periksa manifest `/.well-known/x402.json` memuat SEMUA resource dan harga
  di tantangan 402 sama dengan harga di katalog.

## Verifikasi pintu (read-back)

Jangan percaya "200" dari pintu; bedakan tiga kelas balasan:

| Balasan | Arti |
|---|---|
| JSON `{"ok":true,...}` + id | benar-benar tercatat (dexter, hive402, connskill, payapi, uvd) |
| HTML/SPA dengan 200 | endpoint ada tapi bukan API; TIDAK boleh diklaim terdaftar (blockchainiq, questflow) |
| 409 duplicate / 200 `already_listed` | sudah ada — sukses, bukan gagal |

Cara membaca katalog tiap pintu berbeda; `?q=<host>` sering satu-satunya filter yang bekerja, dan sebagian
pintu menyimpan satu entri per domain (mis. 402index `total=1`) — batas platform, bukan cacat kita.

## Harga & konsistensi

Harga di tantangan 402 adalah sumber kebenaran untuk katalog dan pembeli. Setelah harga diubah, ubah juga
katalog.json + halaman produk, lalu audit (challenge vs katalog) sampai 0 selisih.
