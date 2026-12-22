## 8. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| "Feed mati, 0 item" | redirect tidak diikuti (301/302) | ikuti redirect (urllib default; curl perlu `-L`) |
| CISA 403 | UA default `Python-urllib`/`curl` | kirim UA browser |
| Exploit-DB 500 / `Server Error` | throttle per-IP | jeda, ulang nanti; jangan ganti IP/UA |
| Sumber yang sama muncul tiap hari | tanpa dedup | state hash (`harvest-seen.json`) |
| Skill membengkak dengan 20 CVE | aturan per-CVE ditulis sebagai skill | tulis **kelas** aturan, sebut CVE sebagai contoh |
| "Sudah dipelajari" tapi tidak ada perubahan | tidak ada langkah uji | promosi hanya setelah uji dijalankan |
| Paper menarik tapi tak bisa dipakai | tidak ada artefak | masuk PERLU UJI, jangan jadi aturan |

