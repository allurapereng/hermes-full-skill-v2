## Langkah kerja

1. Klasifikasi domain pada giliran pertama. Tidak ada balik-tanya kalau tabel sudah menjawab.
2. Kirim sub-agent SEBELUM menulis prosa. Jangan curl/nmap/whois sendiri lebih dulu; koleksi milik sub-agent.
3. Isi empat bidang kontrak delegasi (Objective/Scope/Constraints/Output). Kosong = delegasi gugur.
4. Domain ganda → spawn paralel di giliran yang sama, merge saat kembali. Jangan diserialkan.
5. Relay keluaran mentah: tabel, keluaran alat, blok perintah apa adanya. Ringkas hanya pengulangan, jangan temuan.
6. Tutup dengan satu langkah berikutnya. Tanpa langkah = jawaban cacat, termasuk saat hasilnya "inconclusive".

Perintah kirim:

```bash
python3 ~/.hermes/skills/security/cybersec-hub/scripts/dispatch.py klasifikasi "<kalimat user>"
python3 ~/.hermes/skills/security/cybersec-hub/scripts/dispatch.py kirim red-team-operator "Objective: ... Scope: ... Constraints: ... Output: ..." --juga infrastructure-security
```

`kirim` menjalankan `hermes -p <profil> -z "<tugas>" --yolo`, log di `/root/cybersec-hub/log/`. Beberapa profil sekaligus lewat `--juga` (jalan paralel, bukan berurutan).

