# Rollout produk baru di origin VPS (katalog + manifest + beranda + llms)

Alur yang dipakai menambah 17 endpoint (riset, data, keamanan, dev, crypto) sekaligus, semuanya lulus
`17/17`: 402 di luar, `ok:true` lewat `x-inside`, harga katalog = harga gate, satu transaksi nyata.

## 1. Endpoint

- Pola minimal pakai `lib-x402.php` + `lib-baru.php` (helper `nb_finish($hasil,$gate,$start)`, `nb_err()`,
  `nb_get($url,$ttl,$timeout,$maks)`):
  ```php
  require __DIR__ . '/lib-x402.php'; require __DIR__ . '/lib-baru.php';
  x402_kepala();
  $gate = x402_gate('3000', $DESC, $OUT, array('q'));   // 3000 = $0,003
  ... list($d,$r) = nb_get($url, 300, 25, 1048576); ...
  nb_finish(array('query'=>[...], 'count'=>count($items), 'result'=>$items), $gate, $start);
  ```
- Angka harga di `x402_gate` dan `price_units` katalog WAJIB sama (`'2000'` ↔ `0.002`).
- Pilih sumber publik tanpa kunci yang terukur 200 dari VPS: arXiv (`export.arxiv.org/api/query`),
  OpenAlex, NCBI E-utilities, Crossref, Wikipedia REST, HN Algolia, DexScreener, GeckoTerminal,
  Open-Meteo (+ geocoding), Nominatim, Frankfurter (`api.frankfurter.dev/v1`), FIRST EPSS,
  CISA KEV JSON (cache 6 j), npm registry + downloads API, PyPI JSON, archive.org availability,
  CoinGecko simple price. Tahap "sudah ada di katalog?" dicek dulu supaya tidak bikin duplikat
  (gas, ip, blockinfo, txdecode, dns, cve, pkgrisk sudah ada).
- Cache upstream dengan TTL di `nb_get` (arXiv first call ~10 dtk; TTL 300 membuat panggilan berikutnya cepat).

## 2. Daftarkan ke SEMUA artefak (satu produk = banyak berkas)

Skrip sekali jalan (Python) yang menulis ke:

1. `/var/www/x402/katalog.json` + `/var/www/x402/katalog-full.json`
2. `/root/ladang-dana/x402-new/katalog.json` + `gen/katalog.json` (sumber yang dibaca `katalog_build2.py`)
3. `/var/www/x402/.well-known/x402.json` → append `resources[]` (resource `/x402/<slug>.php`,
   accepts: scheme exact, network base, maxAmountRequired = price_units, payTo, asset USDC, maxTimeoutSeconds 120,
   extra {name:'USD Coin',version:'2'}). **Manifest hanya boleh memuat rute `.php` berbayar** — entri non-produk
   (`coba?tool=…`, `delta.json`) membuat pintu pendaftar melaporkan `114/116` selamanya; bersihkan bila ada.
4. `/var/www/x402/openapi.json` → `paths['/<slug>.php'] = {'get': {...}}`
5. `python3 katalog_build2.py` → rebuild `/var/www/x402/x402/katalog.html` (symlink `/x402 -> /var/www/x402`)
6. Halaman produk: `import situs; prods=[situs.norm(x) for x in kat['produk']]; situs.produk_hal(p,prods)`
   lalu tulis ke `/var/www/x402/p/<slug>.html`. **`produk_hal` butuh dict hasil `situs.norm()`** — kirim dict
   katalog mentah → `KeyError 'kategori'`.
7. Beranda: append kartu `<a class="tool" href="/p/<slug>.html" data-n="<slug>" data-c="<cat>" data-p="<price>">…</a>`
   sebelum marker `<a class="more" href="/server/`; desain terbaru (index rive) memakai artikel per-KATEGORI
   `<article class="card c2 reveal">` berisi beberapa tautan `<a href="/p/<slug>.html">` — kalau marker `class="more"`
   tak ada, sisipkan satu artikel kategori baru sesudah artikel terakhir dan pastikan slug barunya muncul di HTML live.
   Samakan semua teks jumlah (title, lede, og:description, `id="s1"`, `<span id="count">`, heading katalog, "See all N").

**Deploy halaman: `situs.py` mengunggah lewat MCP ke jalur HOSTING (`/home/databotm/...`) dan bisa gagal total
(`unggah: 0 ok · N gagal`) tanpa menghentikan build.** Origin VPS melayani dari `/var/www/x402`, jadi setelah build
salin sendiri `gen/p/*` → `/var/www/x402/p/`, `gen/katalog.html` → `/var/www/x402/katalog.html`, lalu
`chown -R www-data:www-data`. Jangan menunggu unggahan hosting; verifikasi dengan `curl` ke URL publik
(`/p/<slug>.html` harus 200), bukan dari keluaran skrip.
8. `llms.txt` regenerasi: daftar kurasi + bagian "New" + jumlah sama dengan katalog.
9. IndexNow: kirim ulang beranda, katalog, katalog-full, llms, openapi, manifest + semua `/p/<slug>.html`.

**Manifest: APPEND ke berkas live, jangan jalankan `build_manifest2.py` buta.** Builder versi sekarang membaca
katalog kurasi dan menulis ke `x402-new/wellknown-x402.json`; menjalankannya saat manifest live berisi 129 resource
dengan katalog 46 menghasilkan **48** — resource lain hilang tanpa galat. Bentuk aman: salin satu entri `resources[]`
yang sudah ada sebagai cetakan, isi `resource`/`description`/`accepts` milik produk baru, append ke
`/var/www/x402/.well-known/x402.json`, lalu buktikan jumlah naik (129 → 133) lewat `curl` ke URL live.

## 4. Sebarkan ke pintu + Bazaar

- Jalankan `daftar69.py` (semua pintu) sesudah manifest bersih; skripnya harus menunjuk host kanonik (bukan sslip).
  Sebelum batch: pastikan pembaca meta memakai kunci katalog yang benar (`category`, `params`, `description`).
  Skrip lama memakai `kat`/`param` yang tidak pernah ada → daftar parameter contoh kosong dan pintu menerima entri
  tanpa contoh; perbaiki pembaca dulu, jangan kirim lalu menambal state.
- Pintu ber-429 (the402, x402dash, agenttools, payapi) dicicil penunggu yang mencoba tiap **5 JAM** — lihat
  `references/registrasi-pintu-dan-kuota.md` (skrip `daftar_ulang_baru.py` pola: cooldown → kirim → tidur 5 jam → Telegram).
  Catat `0/17` pada pintu yang 429 sejak kiriman pertama sebagai "belum terkirim", bukan gagal; kiriman berikutnya
  hanya untuk slug yang belum `ok`.
- Bazaar mengindeks lewat settlement: `sebar_bazaar.py --kirim` membayar self-pay tiap slug baru → semua terindeks.

## 3. Uji wajib

- `php -l` tiap berkas baru.
- Untuk tiap endpoint: tanpa header → `402`; dengan `-H "x-inside: $(cat /etc/x402/inside.key)"` dan URL dari
  `sample_call` → `ok:true` + `count/result` berisi (bukan hanya 200). Skrip loop baca `sample_call` dari katalog.
- Minimal satu pembayaran NYATA lewat `x402-client` (`x402pay.py fetch <url> --allow-mainnet`) → 200 + tx.
- Cek live: `katalog.json` jumlah baru, manifest count, openapi count; screenshot beranda (luber 0, galat konsol 0).

## Jebakan yang terukur

- PHP di VPS ini TANPA `mbstring`: `mb_substr()` / `mb_strlen()` = fatal 500 body kosong walau `php -l` lolos →
  pakai `substr()`; selalu `curl -i`, bukan `curl -s` (body kosong menyembunyikan 500).
- `curl -s` pada endpoint yang fatal mengembalikan string kosong; parse JSON gagal dilaporkan sebagai "parse error"
  padahal akarnya fatal PHP — periksa HTTP code dulu.
- `demo` field katalog untuk produk baru boleh kosong; tetapi `llms.txt`/katalog tidak boleh menautkan
  `/x402/demo/<slug>.json` yang belum dibuat (tautan 404) — buat demo statis atau jangan tautkan. Demo harus
  direkam dari respons `ok:true` nyata (bukan dikarang) dan disimpan sebelum regenerasi `llms.txt`; setelah batch
  produk, uji `curl -o /dev/null -w '%{http_code}'` untuk setiap demo yang ditautkan.
- Setelah menambah produk, hitungan di beranda (kartu + angka) dan `katalog.html` harus ikut; kalau tidak,
  pengunjung melihat "42 produk" di judul namun 25 kartu.
- Uji jalur-dalam lewat HOST KANONIK, bukan `http://127.0.0.1`: loopback menjawab `301` sehingga `json.loads` gagal
  dan endpoint sehat terbaca "rusak". Pakai `https://<domain>/<slug>.php` (+ `-H "x-inside: …"`).
- Backup dulu: `tar czf /root/backup-identitas/situs-sebelum-<tag>-$(date +%H%M%S).tgz` untuk katalog live/root/gen,
  katalog.html, llms.txt, index.html, manifest, openapi.
