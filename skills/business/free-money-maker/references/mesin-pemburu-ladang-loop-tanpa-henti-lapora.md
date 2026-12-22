# Mesin pemburu ladang (loop tanpa henti, laporan otomatis)

## Mesin pemburu ladang (loop tanpa henti, laporan otomatis)

Kalau operator meminta "cari terus, jangan berhenti, laporkan setiap temuan", jangan mengulang pencarian manual tiap sesi —
jalankan mesin loop: `/root/ladang-dana/pemburu.py` (pembungkus `loop_pemburu.sh`, putaran 15 menit, saklar `PEMBURU-STOP`,
registry append-only `REGISTRY.jsonl`, dan laporan Telegram otomatis per temuan BARU — temuan yang sudah pernah dilaporkan
tidak diulang, itu penjaga anti-spam operator). Ringkas cepat: `python3 /root/ladang-dana/pemburu.py --lapor`.

Empat aturan desain yang lahir dari kegagalan nyata — pakai ini saat membangun/memperbaiki mesin sejenis:

1. **Sinyal EARN wajib sebelum melaporkan apa pun.** Direktori pembayaran (mis. x402 bazaar) membanjiri hasil dengan
   resource tempat agen **MEMBAYAR**, bukan dibayar; putaran pertama melaporkan 60 "temuan" yang hampir semuanya begitu.
   Skor = Σ bobot EARN + ½ Σ bobot POS + NEG; `EARN == 0` → bukan ladang uang, jangan dilaporkan.
2. **Verifikasi HALAMAN, bukan hanya teks hasil pencarian.** Mesin pencari mengembalikan korporat generik
   (openai/ibm/britannica) yang lolos skor teks padahal halamannya tidak memuat satu kata earn/bounty/task.
   Kandidat sah = HTTP 200 **dan** tanpa penanda captcha **dan** ada kata EARN di halamannya sendiri.
3. **Uji apakah sumbernya benar-benar hidup dari IP ini, lalu catat angkanya.** Satu sumber mati membuat putaran terlihat
   "nihil" padahal mesinnya sehat; jangan simpulkan mesin rusak sebelum mengukur per-sumber.
4. **Mesin loop yang berhenti sendiri tidak boleh langsung dipasang ke manajer proses** — bungkus loop dulu (skrip yang
   selesai sendiri akan tampak `errored`/restart ribuan kali), dan pastikan statusnya tersimpan setelah reboot.

Tabel sumber hidup/mati, jebakan parsing per sumber, skema baris registry, dan cara menambah sumber:
`references/pencarian-ladang-otomatis.md`.

Tahap 2 (pendalaman): riset mode `deep-research`, prober permukaan agen (`permukaan.py`), dokumen agen yang
terbukti terbaca (minia2a `agent-start.md`, swarm.tips `skill.md`, 402post/agentictrade `llms.txt`), dan
cara membedakan jalur agen dari jalur manusia: `references/perdalaman-riset-dan-permukaan-agen.md`.

