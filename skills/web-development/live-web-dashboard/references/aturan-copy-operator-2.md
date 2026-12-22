# lanjutan

- **Bedakan "sementara hilangkan" dari "hapus permanen".** Frasa sementara ("sementara hilangkan dulu", "tampilkan yang mainan dulu") = bungkus section dalam `<div id="..." style="display:none!important">`, **jangan** buang DOM/JS-nya: render tetap jalan, data tetap dihitung, dan mengembalikannya cukup satu baris CSS. Hapus total hanya bila operator bilang tidak perlu/selamanya. Verifikasi dengan `getComputedStyle(el).display === 'none'` **dan** `el.getBoundingClientRect().height === 0`, lalu cek teks section tidak muncul di `innerText` induknya — status HTTP 200 dan header masih ada di DOM bukan bukti section tersembunyi.
  Kalau operator menyebut sendiri bentuk halaman yang dia mau (mis. "cukup kolom input dan hasil"), hapus kartu lain dari UI tetapi **biarkan endpoint backend-nya hidup** dan catat cara memanggilnya (`curl -X POST 127.0.0.1:8080/<nama>/api/<jalur> -H 'Content-Type: application/json' -d '{...}'`) di `CATATAN.md` panel itu — layar jadi sesuai permintaan tanpa kehilangan kemampuan yang sudah dibangun.


