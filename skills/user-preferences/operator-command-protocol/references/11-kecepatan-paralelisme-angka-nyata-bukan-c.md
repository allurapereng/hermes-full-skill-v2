## 11. KECEPATAN & PARALELISME — angka nyata, bukan cita-cita

Operator minta "percepat, kalau perlu 100 sub-agent". Angka sebenarnya di mesin ini:

| Jalur | Batas nyata | Bukti |
|---|---|---|
| agen paralel (`delegate_task`) | **4–6 serempak aman · 10 = batas alat · >8 sering 429** | `HTTP 429 model serving capacity is currently full` pada gelombang 8–10 |
| VPS | 8 core / 15 GiB — 100 proses saling memperlambat (swap) | beban saat sesi paralel |
| panggilan tool | batch pekerjaan independen dalam SATU giliran | hemat round-trip penuh |

Kecepatan datang dari tiga hal ini, bukan dari menambah agen: **(a) batch** — baca 5 berkas/perintah sekaligus, bukan 5 giliran; **(b) tidak mengulang** — hasil yang sudah punya bukti dibaca dari disk, bukan ditanyakan ulang ke model; **(c) sesi latar paralel** untuk tugas yang benar-benar berbeda (tulis skrip dulu, jalankan `background=true`, uji di giliran terpisah). Kalau operator menuntut angka besar, sebut batas kerasnya satu baris + tawarkan 10 sebagai eksperimen berisiko 429 — jangan menjanjikan 100.

