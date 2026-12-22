# Membersihkan `pm2 list` TANPA menghapus bot (pola aman)

## Membersihkan `pm2 list` TANPA menghapus bot (pola aman)

Operator sering minta "bersihin pm2 list yang mati, TAPI jangan hapus botnya". `pm2 delete <name>`
hanya melepas entri dari daftar PM2 — **folder & kode bot tetap utuh di disk**. Yang harus
dilakukan supaya bot bisa dinyalakan lagi nanti:

```bash
# 1. CATAT dulu script path + cwd tiap entri yang mau dihapus (kalau tidak, cara start-nya hilang)
for n in gxt discord-sniper telegram-bot nuxaris-dash; do
  echo "--- $n ---"; pm2 describe $n 2>/dev/null | grep -E "script path|exec cwd"
done

# 2. Tulis catatan pemulihan ke file permanen (contoh: /root/PM2-DIHAPUS-DARI-LIST.md)
#    isi: tabel nama -> script -> folder + perintah start-nya + daftar bot yang TETAP jalan

# 3. Baru delete (aman: named process, BUKAN `pm2 delete all` / `pm2 kill`)
pm2 delete gxt discord-sniper telegram-bot nuxaris-dash
pm2 save

# 4. Verifikasi folder masih ada
for d in /root/gxt-bot /root/discord-sniper /root/nuxaris-bot; do
  echo "$d: $(ls $d 2>/dev/null | wc -l) file/folder"
done
```

### JANGAN pernah menghapus berbasis pola/kata kunci

`pm2 delete $(pm2 jlist | grep -Ei "scan|sol|hunt")` akan memakan panel operator: kata umum
seperti `sol`, `scan`, `bot`, `panel` muncul di nama panel produksi yang tidak boleh mati. Hapus
HANYA dari daftar nama eksplisit yang sudah ditinjau satu per satu, dan pisahkan "alat sementara
milik agen" dari "panel/sumber uang operator".

Setelah pembersihan massal, dua pemeriksaan wajib sebelum melapor:

1. **Entri yang foldernya sudah dihapus ikut di-`pm2 delete`.** Kalau tidak, PM2 terus merestart-nya:
   `restart=N` bertambah dan status tetap `online` padahal layanannya sudah tidak ada — crash-loop
   yang menyamarkan diri sebagai sehat.
2. **Panel yang seharusnya hidup diuji lewat port-nya, bukan lewat status PM2:**
   `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/` harus `200` untuk tiap panel utama.
   Kalau ada yang ikut terhapus, pulihkan dengan cara start miliknya sendiri
   (`cd /root/<panel> && pm2 start ecosystem.config.js`), ulangi uji sampai `200`, lalu `pm2 save`.
   Laporkan kesalahan itu terbuka di laporan akhir — operator jauh lebih memilih tahu daripada
   menemukan panelnya mati sendiri beberapa jam kemudian.

Catat juga bahwa tidak semua bot punya `ecosystem.config.js` — beberapa dulu di-start via
`pm2 start <file> --name <n> --cwd <dir>`. Kalau path itu tidak dicatat sebelum delete,
cara start-nya hilang dan harus ditebak ulang. Sertakan perintah start lengkap di catatan.

### Pembersihan massal berbasis status (dump → restore → delete)

Kalau yang dibuang bukan daftar nama pilihan tetapi SEMUA entri berstatus `stopped`, catatan manual
tidak cukup: buat dump + skrip pemulih OTOMATIS sebelum menghapus, lalu jalankan hapus di skrip
pembungkus yang sama (jalur pm2 dari sesi agent tetap kena penjaga lifecycle).

```bash
PM2=/root/.hermes/tools/node-26.7.0-linux-x64/bin/pm2
$PM2 jlist > /tmp/pm2.json
# python: tulis {'name','pm_exec_path','pm_cwd','exec_interpreter'} tiap status=stopped -> backup.json
#         dan hasilkan pulih.sh berisi satu baris `pm2 start "<exec>" --name <n> --cwd <cwd> --interpreter <i> `
IDS=$($PM2 jlist | python3 -c "import sys,json;print(' '.join(str(a['pm_id']) for a in json.load(sys.stdin) if a['pm2_env']['status']=='stopped'))")
$PM2 delete $IDS && $PM2 save
```

**`pm_id` dari `jlist` adalah integer** — `' '.join(a['pm_id'] …)` gagal
`TypeError: sequence item 0: expected str instance, int found` dan tidak satu pun terhapus. Selalu `str(...)`.
Verifikasi akhir: `jlist` menghitung `online` dan `stopped` (stopped harus 0), lalu uji port panel utama
`200`; jangan menilai dari keluaran `pm2 delete` yang hanya mencetak id.

