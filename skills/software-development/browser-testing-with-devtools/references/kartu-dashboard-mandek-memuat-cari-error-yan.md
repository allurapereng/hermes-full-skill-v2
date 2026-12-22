# Kartu dashboard mandek "memuat…" — cari error yang DITELAN `catch{}`

## Kartu dashboard mandek "memuat…" — cari error yang DITELAN `catch{}`

Gejala: satu kartu panel tetap menulis "memuat…"/"—" padahal endpoint-nya balas 200 dengan data benar.
Hampir selalu bukan data kosong, melainkan **exception yang ditelan `catch(e){}` kosong** di fungsi pengisi,
sehingga sisa fungsi (termasuk semua `set(...)`) tak pernah jalan. Baca kode saja tidak cukup — buktikan di browser.

Prosedur yang terbukti:

1. Buka halaman di Chrome headless + `--remote-debugging-port`, ambil `webSocketDebuggerUrl` dari
   `http://127.0.0.1:<port>/json` (cari `type == "page"`).
2. `Page.enable` → `Runtime.enable` → `Page.navigate` → **tunggu nyata 10–15 detik** (bukan virtual time).
3. `Runtime.evaluate {awaitPromise:true, returnByValue:true}` memanggil fungsi pengisinya langsung sambil membaca elemen:
   `try { await ppMuat(); hasil='selesai' } catch(e){ hasil='lempar:'+e.message }` + `document.getElementById(id).textContent`.
   Hasil "selesai" **tapi** elemen tetap kosong = error tertelan di dalam fungsi.
4. Ubah sementara `catch(e){}` menjadi `catch(e){ window.__xxErr = String(e&&e.message||e); }`, ulang langkah 3,
   baca `window.__xxErr`. Setelah ketemu, **jangan** kembalikan catch menjadi kosong — biarkan mencatat pesan.
5. Perbaiki di sisi yang benar lalu verifikasi dengan probe yang SAMA (angka di elemen), bukan dengan membaca kode.

Pitfall yang menggigit:

- `chrome --headless --dump-dom --virtual-time-budget=N` **tidak menjalankan timer** (`setInterval`); kartu yang diisi
  lewat interval akan terlihat "memuat…" walau di browser nyata sudah terisi. Verdict hanya dari CDP + tunggu nyata.
- Bentuk data tak sesuai asumsi halaman: endpoint mengirim **objek** (`{"koin":{...}}`) sementara halaman memanggil
  `.forEach` → `TypeError: ...forEach is not a function`, tertelan catch. Normalkan di SATU helper
  (`Array.isArray(x) ? x : Object.values(x || {})`) alih-alih menambal tiap pemanggil.
- Fungsi pengisi bisa benar tapi tak pernah dipanggil sama sekali (`grep -n "<namaFungsi>()" file.html` — pastikan ada
  pemanggilan di luar definisinya; cek juga apakah pemanggilan itu berada di dalam fungsi lain yang tidak pernah jalan).
- `getElementById` mengembalikan elemen PERTAMA; id ganda membuat tulisanmu masuk ke elemen tersembunyi. Periksa:
  `grep -o 'id="[^"]*"' file.html | sort | uniq -d`.
- Status panel harus jujur: kalau sumber data tidak tersambung (mis. saldo `null`), jangan tampilkan label "LIVE" —
  tampilkan "TERHALANG" + sebabnya. Panel yang menulis "LIVE" untuk koneksi mati adalah cacat, bukan kosmetik.

Script siap pakai (jalankan, jangan ketik ulang):

- `scripts/probe_dom.py <url> <id1,id2,...>` — navigasi, tunggu, `Runtime.evaluate` daftar id, cetak JSON nilai elemen.
- `scripts/tangkap_error.py <url>` — kumpulkan `Runtime.exceptionThrown` + `Log.entryAdded` (level error/warning).

