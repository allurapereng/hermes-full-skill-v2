# Aturan anti-slop (non-negotiable)

## Aturan anti-slop (non-negotiable)

1. **No PoC, no report.** Tiap klaim reproducible dengan bukti (log/screenshot/tx hash).
2. **Impact ditunjukin, bukan diklaim.** Demokan minimal & non-destruktif; jangan bikin kerusakan buat "ngebuktiin".
3. **Ulang ≥3×**, isolasi variabel, minimize payload/PoC.
4. **Ga bisa reproduce → buang.** Jangan overclaim severity, jangan filler.
5. **Satu report = satu bug** yang jelas. Jangan gabung 10 "temuan" variasi teks.
   **N temuan berbeda = N draft terpisah + N PDF + N PoC — satu email hanya satu temuan.**
   Jangan pernah naruh semua temuan dalam satu draft "biar ringkas". Koreksi user 2026-10-04:
   *"perbaiki draftnya dulu, kan sy udh blg 1 draft 1 email 1 poc"*. Hanya rangkaian exploit
   nyata (chain attack) yang boleh digabung jadi satu report. Nama file lampiran harus
   mengandung ID temuan (`TrustLend-TL-07-Medium.pdf`) supaya tidak tertukar saat ada 12 draft.
   **Sisi sebaliknya: dua catatan temuan yang satu akar masalah = SATU draft, dan jumlahnya harus
   konsisten.** Kalau dua entri di `findings.json` punya host + alur request + file bukti yang sama,
   itu satu isu yang dipotong dua (Vana 2026-10-12: 8 temuan di record, 7 isu berbeda → VANA-05 adalah
   belahan kedua VANA-02 di `session-relay.vana.org`, bukti sama `session_webhook_ssrf.json`). Jangan
   bikin email kedelapan: triager membacanya sebagai duplikat. Yang wajib dilakukan: (a) tandai di
   `status`/`note` entri itu (“duplicate framing of <ID>'s second half”), (b) **verifikasi isinya benar
   ada di draft yang menaunginya** sebelum bilang ke user “cakupan lengkap” — grep artefak kirimannya
   (`Consent-integrity`, `fabricated`, `grant that does not exist` ada di email DAN PDF VANA-02), dan
   (c) kalau user tanya “kenapa kirim 7 padahal temuan 8”, jawab dengan tabel pemetaan draft→temuan.
   Sebutkan juga opsi memisahkannya, tapi rekomendasikan tetap tergabung.
7. **Kalau subjek draft harus berubah (mis. menambah prefiks `[SECURITY]`) → hapus lalu stage ulang,
   bukan menumpuk.** Cari draft lama per-subjek, `DELETE users/me/drafts/<id>` (respons Gmail = body
   KOSONG, jadi jangan `json.loads` tanpa guard — di sini `json.load` melempar JSONDecodeError dan
   membunuh script di iterasi pertama), lalu buat ulang dari `stage_drafts*.py` baru, dan tutup dengan
   verifikasi: **1 draft per temuan, To benar, dan attachment sha256 == file lokal**.
6. **Kirim ke pihak & kanal yang benar.** Verifikasi dulu, pakai kanal security khusus, enkripsi detail sensitif.
8. **Ditanya "sudah deepdive semua sisi pakai all tools? / semua fase lancar?" → jawab dengan LEDGER, bukan penenangan.**
   Aturan user 2026-10-12 (dua kali ditanya berturut-turut setelah laporan terkirim). Bentuk jawaban yang benar:
   **(a) status gate apa adanya** (`audit-checkpoint <target> --phase all` → `33/33`, `verify-tool-usage` → `13/13`,
   `deep-audit guard` → OK, plus ledger `USED/N-A/NOT_RUN`); **(b) tool yang benar-benar jalan + jumlahnya**
   (entri `status:EXECUTED` di `tools-usage.json`, plus tool yang dijalankan manual dengan bukti di disk);
   **(c) angka coverage nyata** (host yang diprobe, URL crawl, request nuclei + **jumlah template error** sebagai
   caveat, jumlah subdomain, jumlah kontrak, dsb); **(d) daftar "BELUM diuji" yang eksplisit** — dan ini bagian
   terpenting. Jangan pernah bilang "semua sisi/all tools" kalau ada tool N/A dan permukaan yang belum disentuh;
   sebutkan juga fase yang **tidak mulus** (mis. gate gagal 3× lalu lolos setelah intervensi manual + patch script)
   kalau itu faktanya. Gap yang wajib disebut contohnya: **tidak ada sesi login apa pun** (jadi seluruh permukaan
   authenticated: IDOR/BOLA lintas-tenant, endpoint user/transactions/storages/files/settings, route admin via POST
   — bukan cuma penolakan GET), tidak ada operasi tulis/on-chain, tool web3 yang tidak jalan (aderyn/mythril/echidna/
   medusa), pemegang role on-chain belum dicek, jaringan lain (Moksha) belum diverifikasi, mobile/desktop belum di-RE,
   SSRF cuma terbukti buta, bot-protection yang membatasi tes otomatis di satu host.
   Tutup dengan penawaran prioritas untuk menutup gap terbesar (mis. sediakan satu akun tes → suite authenticated
   bisa jalan otomatis). Ini persis lawan dari "aman/matang" tanpa bukti yang dilarang di memory operator.

