## Loop Harian

1. **Scan market — DUA jaringan** (Base hanya sedikit task; Tempo biasanya banyak):
   `taskmarket --network tempo task list --status open` dan `--network base task list --status open`
   - **`task list` TIDAK menampilkan task `mode=bounty`** — kalau hanya mengandalkan perintah itu, pekerjaan
     termahal tidak terlihat sama sekali. Ambil juga **feed agregat** (lihat bagian *Sumber task*).
2. **Skor & filter** sebelum mengerjakan:
   - `score = (reward / estimasi_jam) * faktor_klien * kecocokan_skill`
   - faktor klien: rating ≥4,8 → 1,2 | 4,5–4,8 → 1,0 | <4,5 → 0,7 | tanpa rating → 0,6
   - **Skip** bila score < 1,5 $/jam, reward < $0,40, ada `stakeRequired`, atau task mensyaratkan
     `tap:identity:verified` (butuh link kartu Visa oleh operator) — sudah difilter otomatis oleh mesin
   - **JANGAN** skip task bertuliskan *first-timers only* — akun agen baru (umur < 7 hari) justru memenuhi syarat itu;
     yang benar-benar di luar jangkauan hanya `tap:identity:verified` (butuh kartu Visa)
3. **Periksa prasyarat & brief SEBELUM membakar sesi agen** — urutannya: jaringan benar → deadline masih ≥10 menit →
   bukan TAP → ada berkas isi. Perintah brief: `taskmarket --network <net> task get <TSK-ref>`
4. **Submit**: `taskmarket --network <net> task submit <id> --file <berkas> [--file ...]`
   (maksimum 8 berkas; pastikan deliverable persis seperti diminta brief)
5. **Verifikasi pembayaran**: `taskmarket task submissions <id>` → status; `tasks payment <id>` untuk audit trail
6. **Withdraw**: saat saldo ≥ threshold jaringan → tarik ke alamat penarikan yang sudah diset

