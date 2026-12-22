# Provenance

- Index sumber: `sources/trickest-cve/2025/CVE-2025-23167.md` (indeks CVE Trickest), deskripsi teknis
  menyebut `\r\n\rX`, llhttp v9 sebagai perbaikan, dampak bypass ACL berbasis proxy.
- Repo PoC: https://github.com/abhisek3122/CVE-2025-23167
  commit `ea9834f2cab368e2f7e779b80bf68fc729149923` (2025-07-15, "Lab, Exploit and Output Files").
  sha256 berkas: `lab.js 240f6d2c0566ba5b30a54e6f5c75d73f7cb41e21d39d27b6aedf25f6b01640dc`,
  `exploit.py 4e5f816fb68e7c79820f0054d709def42ed42471ae414e1e709818e89f62bfd0`.
- Lisensi: repo PoC tidak menyertakan berkas LICENSE; Node.js (runtime target) MIT. Skill ini MIT.
- Yang diubah dari sumber dan mengapa:
  - `lab.js` asli hanya punya `/`; ditambah `/admin` + rahasia agar dampak (bypass ACL) bisa dibuktikan.
  - `exploit.py` menembak backend langsung dan hanya menghitung string `HTTP/`; probe ditulis ulang
    memakai `HTTP/1.1`, `Connection: close` di request kedua (deterministik, tidak menggantung) dan
    mendeteksi `FLAG{` — bukan sekadar jumlah respons.
  - Ditambah front `front.py` yang menegakkan 403 `/admin` dan meneruskan byte apa adanya, supaya
    klaim "melewati ACL front" punya lawan nyata di lab.
  - Percobaan dengan `nginx`, `haproxy`, `caddy` dilakukan dan gagal (400) — dicatat sebagai Jebakan.
- CVE-2025-23167 hanya mengenai node 20.x sebelum llhttp v9 (20.19.2); node 22 dipakai sebagai kontrol.
