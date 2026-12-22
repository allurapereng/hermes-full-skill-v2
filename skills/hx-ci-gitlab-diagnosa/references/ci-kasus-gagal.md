# Pola log per sebab

- rules salah: job muncul di pipeline yang tidak diinginkan, atau tidak muncul sama sekali di branch yang seharusnya. Bukti: `grep -n -A4 'rules:'`.
- artifact hilang: `No such file or directory` pada berkas hasil job lain. Bukti: job konsumen tanpa `needs`/`dependencies`.
- variabel kosong: `unbound variable`, URL kosong, auth 401. Bukti: nama variabel tidak ada di `glab variable list`.
- image salah: `bash: not found`, `apk: not found`. Bukti: baris `image:` pada job.
- runner macet: `stuck`, `no runners available`. Bukti: status runner di halaman CI.
