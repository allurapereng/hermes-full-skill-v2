# Rollback panel / skrip ke keadaan sebelumnya

Dipakai saat operator minta "kembalikan ke versi lama terakhir sebelum <perubahan X>". Berlaku untuk panel apa pun
yang punya riwayat `*.bak-<tag>` (server, UI, modul).

## 1. Pilih kandidat dengan bukti isi, bukan nama berkas atau cap waktu

```
ls -la berkas.bak*                                   # daftar + cap waktu
for f in berkas.bak*; do
  echo "$f | $(stat -c %y "$f" | cut -d. -f1)"
  for tok in TOKEN-VERSI-BARU TOKEN-VERSI-LAMA; do
    printf "  %-26s %s\n" "$tok" "$(grep -c "$tok" "$f")"
  done
done
```

- Token pembeda = kunci yang hanya ada di satu versi (kelas status `beli/tunggu/bahaya` vs `lolos/pantau/ditolak`,
  nama modul fitur yang ingin dibatalkan, penanda versi).
- **Nama backup bisa berbohong.** Berkas ber-tag tanggal lama bisa sudah memuat kode versi baru — kandidat yang
  namanya menjanjikan "sebelum X" ternyata sudah berisi X. Yang menentukan hanya isi berkas.
- **Verifikasi dengan menjalankannya, bukan hanya membacanya.** Kalau keluaran `ringkas`/kunci data sama dengan versi
  sekarang, kandidat itu bukan versi lama walau namanya cocok.
- Kalau tidak ada backup tepat di titik yang diminta, pakai yang terdekat SEBELUM token perubahan itu muncul, dan
  sebutkan selisihnya ke operator.

## 2. Amankan keadaan sekarang

```
ST=$(date +%Y%m%d-%H%M%S)
cp server.py      "server.py.bak-sebelum-rollback-$ST"
cp web/index.html "web/index.html.bak-sebelum-rollback-$ST"
```

Tanpa ini rollback bersifat satu arah.

## 3. Pasang + lulus parse

```
cp <kandidat-server> server.py
cp <kandidat-ui>     web/index.html
python3 -c "import ast; ast.parse(open('server.py').read())"
```

Jangan restart berkas yang belum lulus parse. Modul pendamping: cek apakah modul yang diimpor hidup di jalur
`sys.path` si pengimpor — `sys.path.insert(0, "/root")` berarti modulnya bisa ada di `/root`, bukan di folder panel;
grep di folder panel saja bisa memberi kesimpulan "modul hilang" yang salah, dan itu bukan alasan membatalkan rollback.

## 4. Restart + verifikasi 3 lapis

```
<pm2> restart <proses>; sleep 20
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" http://127.0.0.1:8080/<panel>/
curl -s http://127.0.0.1:8080/<panel>/api/data \
  | python3 -c "import json,sys;print(json.dumps(json.load(sys.stdin).get('ringkas',{}))[:300])"
# judul DOM (CDP / --dump-dom) → membuktikan UI yang benar-benar dilayani
```

- Ukuran HTML ikut berubah kalau UI di-rollback — bandingkan angkanya.
- Kunci `ringkas` adalah penanda versi termurah: kunci lama vs kunci baru membuktikan versi mana yang hidup.
- Respons pertama sesudah restart boleh kosong ±20–30 dtk (warmup/cache). Cek `pm2 list` + error log sebelum menyebut crash.

## 5. Kosong sesudah rollback bukan bug sampai dibuktikan

Versi lama biasanya punya saringan yang lebih ketat. Urutannya sebelum melapor:

1. hitung kandidat di hulu (berapa item, berapa yang memenuhi syarat versi lama, umurnya berapa);
2. baca angka saringan dari `ringkas` (mis. `dibuang_umur`, `total`, kelas kosong);
3. bandingkan — kalau memang tidak ada yang lolos aturan lama, itu perilaku benar.

Laporkan "sesuai aturan lama, sekarang kosong karena X" + angkanya. Jangan menyebut "error", dan jangan memperbaiki
diam-diam di luar perintah.

## 6. Catat + beri jalan balik

Tulis `CATATAN-ROLLBACK.md` di folder panel: berkas yang dipasang + waktunya, cara kerja versi lama, angka keadaan
sesudah rollback, dan TABEL perintah pemulihan per versi (termasuk versi yang baru saja ditinggalkan). Tutup laporan
ke operator dengan **opsi bernomor** — biarkan sesuai aturan lama / longgarkan satu ambang tertentu / pulihkan versi
sebelumnya — karena operator memilih nomor, bukan menjawab pertanyaan terbuka.
