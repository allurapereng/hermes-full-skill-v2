## Arsitektur yang sudah terbukti

```
/root/kantor/server.py     python stdlib http.server, port 8116
/root/kantor/web/          index.html + app.js + app.css (SPA, fetch /api/kantor tiap 5 dtk)
proksi 8080                /kantor/* -> 127.0.0.1:8116 (rute ditambahkan di panel utama, bukan diganti)
DIVISI = [ dict(kode=, nama=, jenis=, ketua=, pos=, tugas=[], output=, warna=, pm2=[], pantau=[], tautan=[]) ]
KODE_SAH = ["ANL","GOV","AUD",...]        ← penyaring + urutan tampil
GET  /api/kantor            -> {ok, divisi:[{kode,nama,status,staf,tugas_terakhir,dasar}], ringkas:{...}, waktu}
GET  /<kode>                -> halaman detail divisi (HTML server-side, sebelum fallback berkas statis)
POST /api/kantor/jalan      -> {divisi:[...], sub_per_divisi:N} -> ThreadPoolExecutor(8) -> {ok,id,total}
GET  /api/kantor/jalan/<id> -> {ok, job:{status,total,selesai_n,gagal_n,detik,detik_serial,sub:[...]}}
```

