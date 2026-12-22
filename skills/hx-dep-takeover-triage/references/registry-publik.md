# Endpoint registry publik (yang dipakai skrip)

- `GET https://registry.npmjs.org/<paket>` → `maintainers[]`, `time.modified`, `repository.url`,
  `dist-tags.latest`, `versions[latest].scripts` (cari `postinstall`/`install`),
  `versions[latest].dist.attestations` (provenance rilis).
- `GET https://api.npmjs.org/downloads/point/last-week/<paket>` → `downloads` (konteks popularitas).
- `GET https://api.github.com/repos/<owner>/<repo>` → `archived`, `stargazers_count`, `license`.
- `GET https://api.github.com/repos/<owner>/<repo>/contents/SECURITY.md` (juga `.github/SECURITY.md`)
  → 200 berarti ada kanal laporan; 404 berarti tidak.
- `GET https://api.github.com/repos/<owner>/<repo>/collaborators?affiliation=direct` → hak push
  (butuh token; tanpa token 403).

Arti angka: `maintainers` ≤1 = satu akun bisa merilis apa saja (skor +25). `time.modified` >730 hari
= tak terawat (+20), >365 hari (+10). Tanpa repo (+15) atau repo arsip (+15) = jalur perbaikan putus.
Tanpa SECURITY.md (+10) = laporan sulit masuk. Unduhan <5000/minggu (+10) = sedikit mata.

Batas: registry 404 = paket tidak ada (skor `null`). GitHub 403 = limit, bukan bukti aman.
