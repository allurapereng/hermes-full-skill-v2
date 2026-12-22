## Kantor Hermes3D — agent = PROFIL Hermes (bukan divisi panel)

Kantor bertipe Hermes3D (aplikasi Next + gateway `hermes serve`) menghitung agent dari **profil Hermes**, bukan
dari `DIVISI` di `server.py`. Menambah divisi ke panel tidak menambah agent di kantor, dan sebaliknya.

Prosedur menambah satu agent (terbukti: HUD naik 1 → 4 → 14 → 18):

1. `hermes profile create <nama> --description "..."` — lalu tulis `SOUL.md`-nya sendiri (jobdesk, cara kerja, batas).
2. `pm2 restart hermes-serve` — daftar profil dibaca saat gateway start; tanpa restart agent baru tidak muncul.
3. Jalankan ulang skrip start kantor (`start_h3d.sh`). Token gateway berputar tiap start dan
   `/root/.hermes/hermes3d/settings.json` menyimpan token LAMA yang MENANG atas env → 403 / WS close 1006.
   Skrip wajib menghapus settings lalu start dengan env `HERMES3D_GATEWAY_URL` + `_TOKEN`.
4. Beri rumah di peta 2D: satu `station("lounge_seat", tx, ty, facing)` di `hermesHqMap.ts` **dan** satu entri
   `RUMAH_AGENT` `{tx,ty,r}` di `agentSimulation.ts` (filter memakai `stationSlot.tx/ty`, bukan piksel).
5. Verifikasi ganda: `hermes profile list` (kebenaran disk) **dan** `AGENTS N` di halaman kantor (kebenaran UI).
   Dua angka harus sama; status PM2 bukan bukti.
6. **Perluas juga daftar sub-agent di alat pembagi** (`ketua_alat.py`: daftar `SUBAGEN` per pemimpin + subperintah
   `nyata` yang memanggil orkestrator), lalu **jalankan satu job nyata** dan tunjukkan berkas hasil per agent.
   Membuat profil menaikkan HUD tetapi agent itu **tidak pernah dipanggil** sampai namanya ada di peta tugas —
   gejala yang dilaporkan operator: "cuma koordinator yang kerja". Sub-agent kapabilitas (mis. coding, web, game,
   aplikasi) ditambahkan dengan langkah 1–6 yang sama, masing-masing dengan `SOUL.md` sendiri (jobdesk, batas, bukti
   wajib) dan stasiun/rumah di peta 2D.

Mode 3D punya renderer sendiri (`src/features/retro-office/`) dengan **seed furniture** di
`core/furnitureDefaults.ts`:

- Tata letak pengguna disimpan di `localStorage` dengan `STORAGE_KEY`; mengubah seed TIDAK mengubah apa pun
  sampai versi kunci dinaikkan (`hermes-office-furniture-v9` → `-v10`). Tanpa itu, laporan "meja sudah ditambah"
  terbantah oleh layar yang tetap lama.
- Meja punya id stabil (`desk_cubicle` + `id: desk_N`); menambah baris = blok `desk_cubicle` + `chair` + `computer`
  dengan id baru.
- Bukti wajib: screenshot mode 3D (set `localStorage['hermes-office-render-mode-v1']='3d'` sebelum load) dan vision
  menyebut jumlah meja/agent yang benar-benar tergambar — bukan deskripsi perubahan kode.

Alur perintah berlapis yang dipakai operator: koordinator (pintu masuk + pelapor) → peneliti (riset + gerbang

> lanjut: `references/kantor-hermes3d-agent-profil-hermes-buka-2.md`
