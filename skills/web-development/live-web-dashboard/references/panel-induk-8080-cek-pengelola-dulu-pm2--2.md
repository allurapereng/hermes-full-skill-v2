# lanjutan

   permintaan ke endpoint-nya, bukan dari status PM2.
4. **Frontend pakai path RELATIF** (`fetch('api/status')`, bukan `/api/status`) karena
   prefix `/nama` dibuang saat proksi meneruskan ke upstream. Halaman login pun begitu:
   `action="api/masuk"`, dan sesudah sukses `location.reload()` — bukan `location.href='/'`
   (itu melempar operator ke panel scanner). Kalau satu halaman memuat beberapa jalur,
   turunkan basis sekali dari lokasi: `const BASE = location.pathname.replace(/\/+$/,'')` lalu
   `fetch(BASE + '/api/...')` termasuk `EventSource` dan tautan ekspor. Fetch absolut `/api/...`
   dari halaman di subpath menabrak panel induk dan dibalas 404 JSON milik panel — halaman
   tampak kosong tanpa error yang jelas.
5. **Verifikasi DUA jalur**: `curl -o /dev/null -w '%{http_code}' 127.0.0.1:<port>/`
   dan `127.0.0.1:8080/<nama>/` harus sama-sama 200, lalu login + satu endpoint API
   lewat jalur proksi (cookie sesi harus tembus).
6. **Jangan meneruskan `Cache-Control` lewat `extra`.** `_kirim()` di `panel.py` sudah
   menulis `Cache-Control: no-store` sendiri lalu menambahkan semua isi `extra`; mengirim
   header yang sama lewat `extra` menghasilkan dua header berbeda di respons dan perilaku
   browser jadi tak tentu. Situs statis cukup diproksi GET (tanpa POST) dan dibiarkan
   `no-store` — jangan berburu cache panjang untuk gambar di jalur ini.


