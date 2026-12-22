---
name: src-hunter
description: "Use when hunting SRC/bug-bounty targets black-box."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, bugbounty, src, web, methodology, waf]
triggers:
  - "buru celah di program SRC / bug bounty"
  - "black-box testing endpoint dan parameter target"
  - "butuh strategi WAF bypass dan laporan siap kirim"
dependencies: [burp-suite, ffuf, nuclei, sqlmap, mitmproxy, curl]
metadata:
  hermes:
    category: security
    tags: [src, bugbounty, blackbox, web]
    related_skills: [hajar-web, web-class-playbook, bugbounty-recon, cybersec-hub]
---

## ACTION REQUIRED (kerjakan setelah membaca)

1. `NOW`: pastikan `scope.md` kasus ada dan berisi izin (`auth.status=granted`, domain/endpoint,
   tanggal, akun uji). Tidak ada scope → buat berkasnya manual dulu; **jangan** lanjut tanpa itu.
2. `NOW`: catat program, handle pelapor, dan aturan platform (HackerOne/Bugcrowd/Intigriti/SRC lokal).
3. `NEXT`: cek alat nyata: `command -v ffuf nuclei sqlmap curl jq mitmproxy`; catat yang absen.
4. `NEXT`: baca `../../tool-index.md` **bila ada** di pohon; di library ini berkas itu tidak ada —
   langsung pakai `command -v`.
5. `ACT`: masuk alur kerja. Default: hanya membaca kerangka playbook; `references/payloader/` dan
   `waf-bypass.md` dibuka setelah scope granted dan pengguna meminta payload.
6. `MUST NOT` menganggap "2887 laporan H1" sebagai direktori ter-track (`references/h1-reports/`
   tidak ada di pohon ini) — tabel kasus H1 tertanam di akhir tiap playbook.
7. `MUST NOT` mematikan proteksi antivirus karena korpus payload memicu alarm; periksa blob/hash Git
   dan `docs/SECURITY-REVIEW-2026-09-03.md` lebih dulu.

# SRC Hunter — alur kerja pemburuan celah

Alur kerja **Security Response Center / crowd-testing / bug bounty**: menerjemahkan metodologi
white-box menjadi probe black-box, ditambah statistik kasus nyata dan pustaka payload.

## When to use

- "src 挖洞" / "src testing" / "Security Response Center" / "bug bounty" / "crowd test".
- Disebut: hackerone / h1 / bugcrowd / intigriti / yeswehack, atau WAF bypass.
- Ada kelas: akun sembarang, ubah/hapus sembarang, reset password, akses tanpa autentikasi,
  kredensial default, Actuator/Spring terbuka, Redis tanpa auth.
- Pengguna memberi satu URL atau endpoint API untuk diuji.

Bukan untuk: audit kode white-box murni (pakai `code-audit`); tanya-jawab perbaikan/pertahanan
(pakai diskusi biasa); soal CTF tunggal (bukan alur lingkungan nyata).

## Data yang tersedia

| Kategori | Jumlah |
|---|---|
| Playbook serangan | 19 dokumen |
| Dokumen metodologi umum | 6 |
| Playbook vertikal industri | 3 (bank/telekom) |
| Kamus / kredensial | 3 |
| Template laporan | 1 |
| Payload terstruktur | **305** (177 web + 128 internal) |
| Varian bypass WAF/EDR | **263 langkah**, 23 kelas serangan web |
| Cheat sheet perintah alat | 114 (Nmap/SQLMap/Burp/MSF/…) |
| Kasus HackerOne (High/Critical terpublikasi) | **2887**, dibagi ke 141 MD per weakness |
| Statistik historis WooYun | 88.636 catatan |

Kasus H1 ditempel di akhir playbook terkait (tabel "H1 real case" Top 12 + ringkasan).

## Struktur referensi

```text
src-hunter/
├── SKILL.md                 # berkas ini
├── README.md                # deskripsi proyek
└── references/
    ├── methodology/   6     # cara umum
    ├── playbooks/    20     # playbook serangan (kasus H1 + payload)
    ├── industry/      3     # vertikal
    ├── dictionaries/  3     # kamus/kredensial
    ├── templates/     1     # template laporan
    ├── payloader/    51     # 305 payload; raw/ JSON + by-category/ + tools/ + waf-bypass.md
    └── h1-reports/          # TIDAK ADA di pohon ini (disebut di teks lama)
```

## Alur kerja 5 fase

1. **Intake** — baca aturan program, scope, kelas bug yang dihargai, dan larangan.
2. **Recon** — subdomain, URL, endpoint, parameter; simpan di berkas terpisah per sumber.
3. **Pemetaan permukaan** — petakan tiap parameter ke kelas bug (IDOR, SQLi, SSRF, auth).
4. **Pembuktian** — satu PoC minimal dengan bukti HTTP mentah; kontrol negatif.
5. **Laporan** — judul, dampak, langkah reproduksi, bukti, mitigasi; kirim lewat platform.

## Perintah kunci

```bash
TARGET=https://app.example.com
H="X-Bug-Bounty: handle-anda"

# Recon ringan
subfinder -d example.com -silent | httpx -silent -sc -o alive.txt
katana -u $TARGET -d 3 -jc -o urls.txt
ffuf -u $TARGET/FUZZ -w /usr/share/seclists/Discovery/Web-Content/raft-small-words.txt \
  -H "$H" -mc 200,204,301,302,401,403 -ac

# Uji kelas umum (satu parameter per putaran, simpan request/response)
curl -s -D hdr.txt "$TARGET/api/users/1" -H "$H" -H "Cookie: session=$A" -o body.txt
curl -s "$TARGET/api/users/2" -H "$H" -H "Cookie: session=$A" | head -c 300

# SSRF dengan OOB milik sendiri (jangan DNSLog orang lain)
curl -s "$TARGET/fetch?url=http://<oob-host>/x" -H "$H"

# Spring/Actuator & Redis tanpa auth
curl -s $TARGET/actuator/env | jq '.propertySources[0].properties | keys'
curl -s $TARGET/actuator/heapdump -o heap.bin
redis-cli -h $HOST INFO | head
```

## MCP (opsional)

Skill ini bisa memakai MCP lokal sebagai lapisan alat. Utama: **jshookmcp** (134 alat terpilih /
386 total / 36 domain; bridge Burp Suite, Frida, WASM, anti-debug, adb Android, rekonstruksi
sourcemap). Indeks: `references/tools/mcp-jshook.md`.

Profil default `search` (±3K token) — pakai `mcp__jshook__search_tools` lalu
`mcp__jshook__activate_tools` sesuai kebutuhan, agar tidak memuat `full` (±40K token).

## Garis merah kepatuhan

Tiap playbook punya bagian "jangan lakukan". Garis merah umum:

- ❌ Aset/domain di luar scope → berhenti segera dan lapor.
- ❌ Mengambil PII orang lain → cukup buktikan bisa diakses, lalu musnahkan.
- ❌ Beban berkelanjutan / DoS / trafik besar → cukup 1–3 paket PoC, lalu berhenti.
- ❌ Mengubah data orang lain (walau punya izin tulis) → uji hanya pada objek milik sendiri.
- ❌ Phishing/social engineering di produksi → jangan.
- ❌ Mengirim dugaan tanpa reproduksi → wajib bukti HTTP/screenshot/video.
- ✅ Tandai permintaan dengan header diri (`X-Bug-Bounty: <handle>`).
- ✅ Uji otorisasi dengan dua akun milik sendiri.
- ✅ SSRF pakai domain OOB milik sendiri, bukan DNSLog orang.
- ✅ Sebelum kirim: periksa dengan `references/templates/report-submission.md`.

## Konvensi CLI (belum diimplementasikan)

`srchunter` — mis. `srchunter scope set <program>`, `srchunter recon run`,
`srchunter findings new <type>`. Saat ini hanya penamaan, bukan CLI nyata.

## Konteks industri (2025)

- HackerOne membayar **$81 juta** bonus keamanan dalam setahun; laporan HPSR ke-9 menunjukkan
  lonjakan laporan kerentanan terkait AI sebesar **210%**.
- WAFFLED (ACSAC 2025) menunjukkan bypass WAF lewat perbedaan parsing (mis. body multipart vs
  JSON) masih efektif pada Cloudflare/AWS WAF — uji parsing, bukan hanya payload.
- WooYun (2010–2016) tetap jadi korpus statistik historis yang tidak bisa direproduksi.

## Jebakan

- Menganggap satu 403/401 sebagai "aman" tanpa menguji variasi path, method, versi, header.
- Menembak endpoint di luar scope karena "masih satu domain" — cek aturan program.
- Menyalin payload dari `references/payloader/` tanpa menyesuaikan konteks (WAF, encoding, parser).
- Melaporkan bug duplikat tanpa mencari laporan serupa di hacktivity/tab publik.
- Mengira `references/h1-reports/` ada (tidak); data H1 ada di bagian akhir playbook.
- Menjalankan scan bervolume tinggi; hampir semua program membatasinya dan bisa mem-blacklist.
- Lupa menghapus cookie/token asli dari bukti sebelum diunggah.
- **Endpoint API platform SPA jangan ditebak — rekam dulu.** Pasang `page.on("request", …)` di Playwright, buka halaman yang login, baru pakai prefix yang terlihat (HackenProof: `/api/internal/user`, bukan `/api/v1/users/me` → 404). Token dashboard (JWT) bekerja sebagai `Authorization: Bearer` di prefix itu; akun/2FA/gate poin: `references/platform-hackenproof.md`.
- **Tombol submit yang "tidak mengapa" tapi halaman diam** biasanya ter-intersep elemen lain (Playwright: `intercepts pointer events`) — klik lewat JS `el.click()` setelah isi field, bukan menebak sandi salah.

## Kriteria selesai

- [ ] `scope.md` ada, berisi izin, domain, tanggal, dan akun uji.
- [ ] Setiap temuan punya request + respons mentah (disimpan), langkah reproduksi, dan dampak.
- [ ] Kontrol negatif dijalankan (input tidak sah tidak memicu perilaku yang sama).
- [ ] Kelas bug dipetakan (CWE/OWASP) dan dampak bisnis ditulis.
- [ ] Laporan diperiksa terhadap template sebelum dikirim.

## Sumber

- HackerOne HPSR 2025 (lonjakan 210% laporan terkait AI): <https://hackerone.com/blog/2025-hpsr-researcher-signals> (dibuka 2026-12-21)
- WAFFLED — bypass WAF via parsing discrepancy: <https://arxiv.org/abs/2503.10846> (dibuka 2026-12-21)
- WAF bypass Cloudflare/AWS WAF: <https://altyence.com/blog/waf-bypass-techniques-that-still-work-against>
- `references/5.md` — alur kerja 5 fase
- `references/tools/mcp-jshook.md` — indeks MCP
- `references/playbooks/` — 19 playbook (kasus H1 + payload di akhir)
- `references/payloader/` — 305 payload + `waf-bypass.md`
- `references/templates/report-submission.md` — template laporan
- `references/platform-hackenproof.md` — akun, aktivasi, 2FA (hanya via support), API internal `/api/internal/user`, gate `min_reputation_points`, file poin
