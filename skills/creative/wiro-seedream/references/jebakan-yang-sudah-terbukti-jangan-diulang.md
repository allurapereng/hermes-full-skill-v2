# Jebakan yang sudah terbukti (jangan diulang)

## Jebakan yang sudah terbukti (jangan diulang)

1. **`filesystem-already-exist`** — folder proyek Wiro menolak nama berkas yang sudah dipakai. Skrip ini menambahkan
   akhiran acak pada nama unggahan; kalau memanggil API sendiri, lakukan hal yang sama.
2. **CDN 403 tanpa User-Agent** — `urlretrieve` polos ditolak; unduh dengan header `User-Agent` browser.
3. **Model tetap menambahkan teks** walau diminta "no text". Pakai daftar tegas: `no lettering, no words, no captions,
   no numbers` DAN periksa hasilnya; kalau masih ada, edit ulang: "remove all lettering, keep only shapes".
4. **Seedream bukan pengganti tata letak.** Ia menghasilkan gambar; grid, tipografi, dan angka tetap digambar kode
   (PIL/SVG) supaya presisi dan deterministik.
5. **Jangan pakai `--resolution 2k` untuk entri kecil** — byte membengkak, batas 1 MiB jebol, tidak ada tambahan nilai.
6. **Determinisme**: Seedream tidak deterministik. Simpan berkas hasil (hash-nya), jangan menaruh pemanggilan API
   di dalam render entri yang harus byte-identik; gambar dihasilkan sekali, lalu dipakai sebagai aset.
7. **Unggah ke presigned URL: `POST` multipart, bukan `PUT`.** Leonardo mengembalikan `uploadInitImage{url,id,fields}`;
   arsipkan `fields` + `file=@berkas` sebagai form POST (`curl -F k=v … -F file=@x.png`). `PUT --upload-file` dan
   `PUT --data-binary` dua-duanya dibalas **403** walau URL dan Content-Type benar. Gejalanya menyesatkan:
   autentikasi sukses, hanya unggahan yang ditolak — jangan simpulkan kunci salah atau rotasi kunci.
8. **Leonardo edit: v1 `init_image_id` SAH — syaratnya unggah multipart + jeda.** `POST /v1/generations`
   (`modelId`, `init_image_id`, `init_strength`, `alchemy:true`) menjawab `{"error":"init image unavailable"}`
   bila unggahan lewat `PUT` (403, jadi tidak pernah terdaftar) atau bila generation dipanggil segera setelah
   unggah. Beri jeda ±5 detik; sukses ditandai `sdGenerationJob.generationId` + `cost.amount`.
9. **Panggilan API dan unduhan hasil Leonardo lewat `curl`, bukan urllib.** `urllib` balas 403 pada POST/GET API
   maupun pada `urlretrieve` gambar hasil; `curl -sS -H "authorization: Bearer …"` dan `curl -sSL -o out url` lolos.
   (Wiro tetap: CDN butuh User-Agent.)

10. **Env proxy yang diwarisi mematikan panggilan Wiro/Leonardo.** Kalau sesi disetel lewat proxy (mis. untuk
   gateway yang menolak IP kita), `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` ikut dipakai `curl`/`urllib` ke
   `api.wiro.ai` dan CDN-nya → `501 Tor is not an HTTP Proxy`, timeout, atau berkas hasil 0 byte. Obat: jalankan
   `unset HTTP_PROXY HTTPS_PROXY ALL_PROXY` (dan `NO_PROXY=api.wiro.ai,cdn.wiro.ai`) sebelum generate/unduh; proxy
   hanya dipakai untuk panggilan yang memang membutuhkannya. Gejala ini menyerupai kunci mati — periksa env dulu
   sebelum mencurigai kunci.

