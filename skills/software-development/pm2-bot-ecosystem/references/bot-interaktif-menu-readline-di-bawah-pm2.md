# Bot Interaktif (menu / readline) di Bawah PM2

## Bot Interaktif (menu / readline) di Bawah PM2

Banyak bot pihak ketiga dirancang sebagai CLI menu (`Pilih > ` + `readline`). `pm2 start node bot.mjs` akan **menggantung di menu selamanya** — proses terlihat `online` tapi tidak pernah memilih apa pun, jadi "bot jalan tapi gak ngapa-ngapain".

Pola tanpa mengedit kode bot (stdin dijaga terus supaya tidak EOF):

```bash
#!/bin/bash
# wrapper.sh — jalankan bot CLI menu via PM2
cd "$(dirname "$0")"
{ sleep 3; echo '2'; tail -f /dev/null; } | node bot.mjs
```

- `echo '2'` memilih menu (klaim/daemon); `tail -f /dev/null` menjaga pipe tetap terbuka. Kalau stdin EOF, Node keluar dengan **exit 0** dan bot terlihat "mati sendiri" padahal cuma kehabisan input.
- Stop/start = `pm2 stop|restart <name>` (state yang dipersist ke disk tetap utuh). Kalau bot butuh pilihan menu dinamis, pakai file konfigurasi/wrapper yang membaca variabel, bukan menumpuk `echo`.
- Alternatif lebih bersih: patch kecil di script bot supaya startup non-interaktif (lihat pitfall entry-guard di bawah) — hanya kalau operator mengizinkan menyentuh kode bot.

**Mode auto non-interaktif (pola yang operator pilih):** patch supaya bot masuk jalur daemon kalau `process.argv.includes('--claim') || !process.stdin.isTTY` — di bawah PM2/nohup `isTTY` selalu falsy, jadi bot otomatis jalan loop tanpa bergantung argumen PM2; di terminal interaktif tetap dapat menu. Lengkap dengan loop-restart `runClaims()` (catch error → tunggu 60s → ulang, handle SIGINT/SIGTERM) supaya permanent-stop pun tidak membunuh proses.

🔴🔴 **ENTRY-GUARD ESM GAGAL DI BAWAH PM2 (proses "online" tapi nol aktivitas, log 0 byte)**

Banyak bot ESM memakai guard auto-jalankan di akhir file:
```js
if (import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) main();
```
Di bawah PM2 fork mode ini **SELALU false** — PM2 tidak spawn `node bot.mjs` langsung, tapi spawn wadah `.../pm2/lib/ProcessContainerFork.js` yang me-load script kamu (`argv[1]` = wadah itu). Akibatnya `main()` tak pernah dipanggil, tapi proses tetap `online` karena injected monitor PM2 menahan event loop → log 0 byte, `strace` nol syscall aplikasi, semua kesan "bot bengong padahal gak crash".

Bukti empiris 30 detik (jangan nebak dari `pm2 describe` — args tercatat di config tapi beda dengan argv proses asli):
```js
// probe.mjs — pm2 start probe.mjs --name probe --no-autorestart; cat probe-out.txt
import fs from 'fs'; import { pathToFileURL } from 'url'; import path from 'path';
fs.writeFileSync('probe-out.txt', [
  'argv1=' + process.argv[1],
  'import_meta=' + import.meta.url,
  'match=' + (import.meta.url === pathToFileURL(path.resolve(process.argv[1] || '')).href),
  'isTTY=' + String(process.stdin.isTTY),
].join('\n'));
```
Fix (di bot asli, backup dulu):
```js
const launchedByPm2 = /ProcessContainerFork\.js$/.test(process.argv[1] || '');
const launchedDirect = import.meta.url === pathToFileURL(path.resolve(process.argv[1] || '')).href;
if (launchedDirect || launchedByPm2) main().catch(...);
```
Verifikasi wajib setelah fix: isi log PM2 non-0 byte + ada baris aktivitas loop (bukan cuma `status: online`). `status online` + log 0 = GEJALA BUG INI, bukan bukti sehat.

**ecosystem config di folder bertipe ESM:** kalau `package.json` folder bot punya `"type": "module"`, file konfigurasi PM2 WAJIB ber-ekstensi `.cjs` (atau `module.exports` gagal: `ReferenceError: module is not defined`) — `mv ecosystem.config.js ecosystem.config.cjs`, `pm2 start ecosystem.config.cjs`.

**Bot yang meng-EDIT config-nya sendiri saat runtime (retire/delete baris):** pola proxy-rotasi menghapus baris dari `proxy.txt` tiap proxy gagal — dengan semua proxy mati, file terkuras habis dan mode bisa jatuh ke `direct` (tanpa proxy) diam-diam saat restart. Jaga master copy (`proxy-master.txt`) + guard `setInterval(60s)` di dalam bot: baca jumlah baris live vs master, kalau kurang → `copyFile(master, live)` + log warn jelas. Tanpa ini, "retry sesuai logic bot" justru menghabiskan konfigurasi.

**Tukar daftar proxy (workflow yang operator minta):** validasi cepat format saja (jumlah baris, unik, ada scheme `http://`) → backup daftar lama (`cp proxy-master.txt proxy-master.txt.bak-<label>`) → tulis `proxy.txt` + `proxy-master.txt` → `pm2 restart <nama-bot>` → **baca log bot sebagai vonisnya**. JANGAN rangkaian tes manual berulang (curl/`socket.connect` puluhan kali) antar swap — operator: "gak usah test-test proxy gitu terus kelamaan, langsung masukin aja" — log bot sendiri sudah ngetes tiap percobaan klaim dan lebih jujur (state, retry, cooldown per proxy).

**Semua daftar proxy gagal dari VPS tapi operator tes dari PC = jalan? Diagnosis urut SEBELUM menukar daftar lagi** (menukar list tidak memperbaiki drop di jalur jaringan):
1. `iptables -L OUTPUT -n -v` → wajib `policy ACCEPT` + cek `ufw status` (ufw umumnya hanya INPUT). Kalau bersih → bukan firewall VPS.
2. TCP connect ke host NETRAL (1.1.1.1) di port yang sama dengan port proxy → timeout = SYN keluar tak pernah dibalas ke port itu di mana pun.
3. TCP connect ke IP proxy di port 80 (atau 443) → RST/OK = jalur ke IP itu hidup, jadi yang diblok khusus port-nya.
Kesimpulan pola ini: drop di egress provider/panel (security group / upstream filtering), **tidak bisa difix dari dalam VPS** — eskalasi ke panel provider ke operator. Port 22/80/443 selalu hidup = kandidat kuat: cari varian proxy ber-port 443, jalur yang terbukti tembus.

**Pitfall mengemudikan menu secara non-interaktif: JANGAN menumpuk semua input sekaligus.**
`printf '1\n100\n\nq\n' | node bot.mjs` → baris yang tiba sebelum `rl.question()` berikutnya terdaftar sudah dibuang oleh readline, lalu EOF mengakhiri proses senyap dengan exit 0. Gejalanya: output berhenti tepat di tengah prompt, EXIT=0, tidak ada error. Beri jeda antar input:

```bash
( printf '1\n'; sleep 1; printf '100\n'; sleep 8; printf '\n'; sleep 1; printf 'q\n' ) | node bot.mjs
```

