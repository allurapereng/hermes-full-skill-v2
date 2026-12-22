## 4. Ekstraksi dan klasifikasi opcode

### Tabel opcode contoh (berdasarkan kasus yang ada)

| Opcode | Jenis operasi | Ciri |
|--------|---------------|------|
| 0 | BRANCH | `d[7]=xxx` lompat tanpa syarat |
| 1 | CALL | `W(C[Y], null, function(){...})` panggilan fungsi tertanam |
| 2 | ARITH | `d[4]=0`, `d[7]=72` penugasan variabel |
| 3 | ARITH | `d[0]=d[1][C[x]]`, `d[5]=d[0]<d[3]` perbandingan |
| 4 | STORE | `d[8]=d[5] in d[4]` akses properti / cek keberadaan |
| 5 | ARITH | `d[8]=d[4]-d[8]` aritmetika |
| 6 | RETURN | `return gV`, `throw` (nilai kembali / lempar) |
| 7 | ALLOC | `d[6]=[]`, `d[6][C[8]](...)` push |
| 8 | BRANCH | `d[7]=d[k]?512:425` lompat bersyarat |
| 9 | STRING | `d[6][C[t]]=d[m]`, `new fh(...)` regex |
| 10 | ALLOC | penyiapan argumen fungsi, pembuatan call stack |
| 11 | STRING | `new fh("\\s", d[5])` pencocokan regex |
| 12 | STORE | `P[d[9]]=d[4][C[H]](d[3])` transfer data |
| 13 | CALL | `C[9][113]=d[9]` inisialisasi modul |
| 14 | STRING | `d[8]=d[9]+d[m]` penggabungan string |
| 15 | RETURN | `return EL;` nilai kembali fungsi |
| 16 | ALLOC | `var r,P,Z,B...` deklarasi variabel lokal |
| 17 | ALLOC | `(Z=[])[C[8]](69,T,445)` inisialisasi array statis |
| 18 | TABLE | inisialisasi tabel fungsi/tipe |
| 19 | EXCEPTION | `try { for (var RK=x; ...` loop try-catch |
| 20 | DOM | `Is[d[o]]` operasi DOM |
| 21 | STORE | akses aman properti global/objek |
| 22 | STRING | `new fh(r,v)` pemrosesan string/regex |
| 23 | BRANCH | akses aman try...catch + lompat bersyarat |
| 24 | CALL | `W(C[2], null, 8, z, FL)` panggilan multi-argumen |
| 25 | EXCEPTION | `try{...}catch(C){...}` tangkap eksepsi + lompat |

### Kode status pemanggil (bukan opcode)

| Kode | Arti | Penanganan |
|------|------|------------|
| 0 | validasi lolos | ambil sessionId + sig |
| 300 | diblokir risk engine | tidak bisa diteruskan |
| 8778 | verifikasi gagal, perlu ulang | ulangi operasi |
| 8776 | terlalu cepat, perlu ulang | tambah jeda lalu ulangi |
| 69634 | gagal umum | periksa parameter |
