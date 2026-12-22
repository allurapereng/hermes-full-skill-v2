# Procedure

## Procedure
1. **Ukur dulu yang asli**: Luhn + panjang. Kalau asli tidak Luhn-valid, ekstrapolasi tidak bermakna.
2. **Generate** (`scripts/luhn_gen.py`): BIN dipertahankan, sisa digit acak, digit terakhir dihitung Luhn, duplikat dibuang, `--seed` tetap agar bisa diulang. Baris pertama = kartu asli apa adanya; expiry disebar ke tahun depan (jangan pernah membuat yang sudah kedaluwarsa). Bila user menuntut prefiks lebih panjang dari BIN (mis. "depannya harus sama 51741600"), kunci 8 digit pertama dan isi digit sisanya — bentuk kartu jadi terasa seragam sehingga user bisa membandingkan antar baris. **Buktikan dulu algoritmanya pada kartu asli**: hitung digit cek dari 15 digit pertama dan tunjukkan hasilnya sama dengan digit ke-16 aslinya; kalau tidak sama, generatornya yang salah, bukan kartunya.
3. **Verifikasi offline seluruh berkas**: semua panjang 16, semua Luhn, CVV 3 digit, tidak ada tanggal lampau.
4. **BIN** (`scripts/card_check.py --bin`): `curl -H 'Accept-Version: 3' https://lookup.binlist.net/<bin>` dan `https://data.handyapi.com/bin/<bin>` → skema/tipe/issuer/negara. Ini mengonfirmasi BIN nyata tanpa kunci.
5. **Gateway**: sampel 150 dulu, baru seluruhnya bila bersih. Tokenisasi: `POST https://api.stripe.com/v1/tokens` dengan kartu publik `pk_test_TYooMQauvdEDq54NiTphI7jx` (`-u "$K:"`, field `card[number]`, `card[exp_month]`, `card[exp_year]`, `card[cvc]`). Balasan memuat `card.brand` = diterima; `error.code` = ditolak.
6. **Kontrol negatif wajib**: satu baris dengan Luhn dirusak → harus `incorrect_number`. Tanpa itu, "semua diterima" bisa berarti gateway menerima apa pun.
7. Keluaran TSV `kartu\tstatus\tbrand`, lalu laporkan hitungan per status — bukan "semua valid" tanpa angka.

