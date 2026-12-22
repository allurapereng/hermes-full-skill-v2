---
name: attack-chain
description: "Use when planning multi-stage red-team chains."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, red-team, attack-path, mitre, lateral-movement, c2]
triggers:
  - "rencanakan rantai serangan multi-tahap dari akses awal ke domain"
  - "petakan jalur serangan ke MITRE ATT&CK v18"
  - "pilih langkah berikutnya setelah dapat webshell atau kredensial"
dependencies: [nmap, nuclei, impacket, bloodhound-ce, sliver, mitre-cti]
metadata:
  hermes:
    category: security
    tags: [red-team, attack-path, mitre-attck]
    related_skills: [hx-pentest-router, windows-ad, hajar-web, hajar-kontrak]
---

# Attack Chain Orchestration

Skill orkestrasi untuk tugas **multi-tahap**: memilih urutan fase, memetakan tiap langkah ke
MITRE ATT&CK, lalu menyerahkan eksekusi ke skill spesialis. Satu tahap saja tidak perlu lewat sini.

## When to use

- Tugas menyebut satu rantai penuh: recon → akses awal → eksekusi → eskalasi → lateral → tujuan.
- Sudah ada titik pijak (webshell, kredensial, sesi) dan perlu merencanakan langkah berikutnya.
- Perlu menilai "dari celah ini bisa sampai mana" — nilai rantai, bukan satu bug.
- Perlu rencana dengan urutan fase, alat per fase, dan titik keputusan.
- Bukan untuk: satu langkah tunggal — port scan (`hx-pentest-router`), SQLi (`hajar-web`), AD
  mendalam (`windows-ad`), APK/biner (`hx-m-reverse-suite`), kontrak (`hajar-kontrak`).

## Kapan TIDAK lewat sini (routing langsung)

| Tugas | Skill |
|---|---|
| Port scan / enum saja | `hx-pentest-router` |
| SQLi / XSS / bug web | `hajar-web`, `web-class-playbook` |
| AD: Kerberoast, ESC1–17, BloodHound | `windows-ad` |
| Reverse biner/APK/firmware | `hx-m-reverse-suite`, `re-charter` |
| Audit kontrak | `hajar-kontrak` |
| Mobiles/JS signing | `mobile-reverse`, `js-reverse` |

## Peran skill ini

```text
Tugas multi-tahap
   ↓
attack-chain (rencanakan urutan + titik keputusan)
   ↓ distribusi ke skill spesialis
   ├── hx-pentest-router   → tool & langkah awal
   ├── hajar-web           → eksploitasi web
   ├── windows-ad          → domain / AD
   ├── hx-m-reverse-suite  → biner, APK, firmware
   ├── js-reverse          → signature frontend
   └── cloud-k8s           → cloud/K8s
   ↓ tiap fase kembali ke sini untuk evaluasi
   ↓
laporan + diagram jalur
```

## Pohon keputusan jalur

```text
1. Target apa? (Web / internal / cloud / mobile / IoT)
2. Sudah punya apa? (akses eksternal / kredensial / titik pijak)
3. Tujuan akhir? (domain admin / data / bukti dampak)
4. Batasan? (waktu, stealth, sistem yang tak boleh disentuh)
   ↓
Pilih jalur terpendek; jika buntu → kembali dan pilih alternatif
```

## Fase dan pemetaan ATT&CK (v18, rilis 28 Okt 2025)

| Fase | Tactic (ATT&CK) | Contoh teknik | Skill |
|---|---|---|---|
| Recon | Reconnaissance / Resource Development | T1595 Active Scanning, T1589 Gather Identity | `hx-pentest-router` |
| Initial Access | Initial Access | T1190 Exploit Public-Facing App, T1566 Phishing | `hajar-web` |
| Execution | Execution | T1059 Command & Scripting Interpreter | `windows-ad` |
| Persistence | Persistence | T1136 Create Account, T1053 Scheduled Task | `windows-ad` |
| Privilege Escalation | Privilege Escalation | T1068 Exploit for Priv Esc, T1548 Abuse Elevation | `windows-ad` |
| Defense Evasion | Defense Evasion | T1562 Impair Defenses, T1070 Indicator Removal | `references/edr-av-evasion.md` |
| Credential Access | Credential Access | T1003 OS Credential Dumping, T1558 Kerberoasting | `windows-ad` |
| Lateral Movement | Lateral Movement | T1021 Remote Services, T1550.002 Pass the Hash | `windows-ad` |
| Collection / C2 | Collection, Command & Control | T1071 Application Layer Protocol, T1573 Encrypted Channel | `references/persistence.md` |
| Exfiltration | Exfiltration | T1041 Exfil Over C2 | — |
| Impact | Impact | T1486 Data Encrypted for Impact | — |

Catatan v18: fokus pada **Detection Strategies** (deteksi berbasis analitik, ancaman tinjauan
ulang), plus pembaruan Mobile dan ICS. Rujuk ID teknik di laporan agar selaras dengan deteksi biru.

## Langkah kerja

1. Tulis tujuan, batasan, dan aset yang tak boleh disentuh (satu paragraf).
2. Petakan fase yang benar-benar diperlukan — buang fase yang tak menjawab tujuan.
3. Untuk tiap fase, pilih satu alat utama + cadangan; tulis perintahnya.
4. Tetapkan **titik keputusan**: apa yang harus terlihat agar lanjut, dan kapan berhenti.
5. Jalankan fase, catat bukti (`E-*`: perintah, keluaran, waktu, host).
6. Setiap akhir fase: evaluasi ulang (masih jalur terpendek? ada jalur lebih murah?).
7. Akhiri dengan laporan + diagram jalur yang hanya memuat langkah terbukti.

## Perintah kunci

```bash
# Fase recon — satu putaran cepat
subfinder -d example.com -silent | httpx -silent -sc -title -o web.txt
nuclei -l web.txt -severity high,critical -o nuclei.txt

# Fase credential access (AD) — lihat windows-ad untuk detail
bloodhound-ce-python -c All -u user -p 'pass' -ns 10.0.0.1 -d corp.local --zip

# Fase lateral — cek akses sebelum eksekusi
nxc smb 10.0.0.0/24 -u user -p 'pass' --shares

# Fase C2 — catat sesi, jangan jalankan di luar scope
sliver> sessions
sliver> use <id>
```

## Tujuh. Pembersihan jejak (anti-forensik)

Dijalankan **hanya** sebagai bagian dari latihan/engagement dengan aturan main tertulis; tujuannya
menguji deteksi, bukan menutupi aktivitas jahat.

```bash
# Windows — log
wevtutil cl Security
wevtutil cl System
wevtutil cl Application

# Linux — log
: > /var/log/auth.log
: > /var/log/syslog
history -c && history -w

# Timestamp
touch -t 202301010000 /path/to/file

# Memori: pastikan dump Mimikatz dihapus, beacon C2 keluar, berkas sementara bersih
```

## Aturan operasi

### Tiga pegangan

1. **Semua operasi harus punya otorisasi tertulis.**
2. **Data yang diekspor dianonimkan.**
3. **Bersihkan jejak setelah selesai (termasuk memori).**

### Disiplin

- Nilai risiko tiap aksi (rendah/sedang/tinggi/kritis) sebelum menjalankannya.
- Aksi berisiko tinggi: kabari penanggung jawab lebih dulu.
- Simpan log operasi (waktu, aksi, hasil).
- Temuan kritis dilaporkan segera; jangan memperluas eksploitasi.
- Jangan ganggu ketersediaan layanan (tanpa DoS).
- Jangan mengunduh data pengguna nyata.

### Kegagalan umum

| Penyebab | Akibat | Pelajaran |
|---|---|---|
| Dump Mimikatz tidak dibersihkan | jalur serangan terlacak penuh | bersihkan segera |
| Domain C2 ditandai threat intel | koneksi pertama diblokir | domain baru + fronting |
| Email phishing memicu DLP | tim biru waspada lebih awal | uji aturan gateway dulu |
| Lateral memicu honeypot | niat terbuka | kenali honeypot dulu |

## Alat

- **Recon**: `subfinder` `amass` `httpx` `naabu` `katana` `gau` `dnsx` `nmap` `whatweb`
- **Eksploitasi**: `nuclei` `sqlmap` `sstimap` `xsstrike` `burpsuite` `metasploit`
- **Privilege escalation**: `winPEAS` `linpeas` `GodPotato` `PrintSpoofer`
- **Lateral**: `mimikatz`/`nxc` `impacket` `bloodhound-ce` `certipy` `coercer` `responder` `evil-winrm`
- **C2**: `sliver` `havoc` `mythic` `adaptixc2` (Cobalt Strike bila berlisensi)
- **Wireless/physical**: `fluxion` `aircrack-ng` `proxmark3` `rubber-ducky`

BloodHound: **BloodHound CE** (Collector baru) — `BloodHound-Legacy` sudah usang; jangan ikuti
panduan lama yang memakai `SharpHound.exe` + database Neo4j 3.x.

## Jebakan

- Merencanakan fase yang tidak menjawab tujuan — rantai panjang tanpa nilai bukti.
- Menjalankan lateral sebelum memverifikasi akses (satu kali login gagal bisa memicu lockout).
- Menganggap tool output = bukti; simpan request/respons mentah.
- Lupa catat waktu & host di log — laporan tak bisa direproduksi.
- Memakai ATT&CK tanpa ID teknik; tim biru tidak bisa memetakan ke deteksi.
- Membersihkan jejak di luar aturan main tertulis (merusak bukti audit).
- BloodHound Legacy: data collector usang tidak kompatibel dengan CE.

## Kriteria selesai

- [ ] Rencana menyebut tujuan, batasan, dan aset yang dikecualikan.
- [ ] Tiap fase punya alat, perintah, dan titik keputusan.
- [ ] Setiap langkah terbukti punya bukti `E-*` + ID teknik ATT&CK.
- [ ] Jalur akhir digambarkan (diagram) dan hanya memuat langkah terbukti.
- [ ] Langkah yang gagal dicatat beserta alternatif yang dicoba.

## Sumber

- MITRE ATT&CK v18 (28 Okt 2025, v18.1): <https://attack.mitre.org/resources/updates/updates-october-2025/> (dibuka 2026-12-21)
- What's new in ATT&CK v18: <https://picussecurity.com/resource/blog/whats-new-in-mitre-attack-v18>
- BloodHound Legacy peringatan: <https://github.com/SpecterOps/BloodHound-Legacy>
- C2 detection (Sliver/Havoc/Brute Ratel): <https://nhimg.org/sliver-havoc-brute-ratel-detection-guide>
- `references/reconnaissance.md`, `references/initial-access.md`, `references/lateral-movement.md`
- `references/privilege-escalation.md`, `references/persistence.md`, `references/edr-av-evasion.md`
- `references/action-required.md`, `references/attack-playbooks.md`, `references/lifecycle-checklist.md`
