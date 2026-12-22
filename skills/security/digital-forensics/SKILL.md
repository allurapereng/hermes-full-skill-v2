---
name: digital-forensics
description: "Use when analyzing memory, disk, or host artifacts."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, forensics, ir, volatility, timeline]
triggers:
  - "analisis dump memori Volatility"
  - "buat timeline artefak host"
  - "triage insiden dan ekstrak IOC"
dependencies: [volatility3, plaso, tshark, kape]
metadata:
  hermes:
    category: security
    tags: [forensics, incident-response, memory, timeline]
    related_skills: [malware-analysis, threat-hunting, protocol-reverse]
---

# Digital Forensics & IR Artifacts

Forensik dan respons insiden yang berizin: amankan bukti lebih dulu, baru analisis. Tujuannya
menghasilkan **timeline yang bisa direproduksi** dan IOC yang bisa diverifikasi — bukan cerita.

## When to use

- Ada dump memori, image disk (E01/DD), atau kumpulan artefak host dari insiden.
- Need membangun timeline: kapan proses jalan, kapan koneksi terjadi, file apa berubah.
- Perlu mengekstrak IOC (hash, domain, IP, path) untuk `threat-hunting` atau `malware-analysis`.
- Bukan untuk: uji penetrasi aktif (pakai `attack-chain`); reverse sampel (pakai `malware-analysis`);
  pemulihan data tanpa konteks insiden; analisis PCAP murni (pakai `protocol-reverse`).

## Pagar & batas

- Kerjakan **salinan**; media asli ditulis proteksi (write blocker) dan di-hash.
- Catat chain of custody: siapa, kapan, dari mana, hash apa, disimpan di mana.
- Jangan menjalankan sampel/biner mencurigakan di mesin analisis; pakai VM terisolasi.
- Jangan mengubah timestamp atau metadata bukti; semua ekspor ke direktori kerja terpisah.
- Data pribadi pihak ketiga diredaksi sebelum masuk laporan.

## Langkah kerja

1. **Amankan bukti.** `sha256sum` image/dump, simpan hash di file terpisah, catat waktu (UTC) dan
   alat akuisisi. Untuk disk: gunakan write blocker; untuk memori: catat tool dan versi.
2. **Triage cepat.** Tentukan jenis bukti dan pertanyaan yang harus dijawab (mis. "proses apa yang
   membuat koneksi keluara?"). Jangan mulai dari plugin acak.
3. **Memori (Volatility 3).** Jalankan `windows.info` dulu untuk memastikan profil/versi kernel;
   Volatility 3 mengambil symbol (PDB/ISF) dari server Microsoft saat diperlukan.
4. **Proses & jaringan.** `windows.pslist`, `windows.pstree`, `windows.cmdline`, `windows.netscan`,
   `windows.dlllist`, `windows.handles`. Simpan output ke file per plugin.
5. **Host artifacts.** Prefetch (eksekusi), Amcache/Shimcache (bukti eksekusi), Event Log
   (Security/PowerShell 4104/Sysmon), registry Run/RunOnce, scheduled tasks, services, WMI.
   KAPE dengan target `EvidenceOfExecution` mengumpulkan Prefetch/Amcache/Shimcache sekaligus.
6. **Timeline.** Gabungkan dengan Plaso/timesketch atau Timeline Explorer; normalisasi ke UTC dan
   tandai sumber setiap baris. Cari klaster waktu (mis. eksekusi → koneksi → file dihapus).
7. **Jaringan.** `tshark` untuk sesi, DNS, dan ekspor objek; cocokkan dengan timestamp memori.
8. **IOC dan laporan.** Daftar IOC dengan tipe, nilai, sumber (plugin/timestamp), dan tingkat
   keyakinan. Pisahkan fakta dari inferensi.

## Contoh

```bash
# 1) Hash dan catat
sha256sum mem.dmp | tee mem.dmp.sha256
date -u +"%Y-%m-%dT%H:%M:%SZ  acquisition"

# 2) Volatility 3
python3 vol.py -f mem.dmp windows.info
python3 vol.py -f mem.dmp windows.pslist > pslist.txt
python3 vol.py -f mem.dmp windows.pstree > pstree.txt
python3 vol.py -f mem.dmp windows.cmdline > cmdline.txt
python3 vol.py -f mem.dmp windows.netscan > netscan.txt

# 3) PCAP: DNS unik dan sesi
tshark -r case.pcap -Y dns -T fields -e dns.qry.name | sort -u > dns.txt
tshark -r case.pcap -q -z conv,tcp > conv.txt

# 4) Timeline dengan Plaso (contoh input direktori bukti)
log2timeline.py --storage-file timeline.plaso evidence/
psort.py -o l2tcsv timeline.plaso -w timeline.csv
```

```text
KAPE (Windows, salinan):
KAPE.exe --tsource C --tdest D:\out --target EvidenceOfExecution --zip
# lalu parse dengan PECmd / AmcacheParser / AppCompatCacheParser
```

## Edge case

- **Symbol memory tidak cocok:** Volatility 3 butuh `windows.info`; jika build kernel tidak dikenal,
  symbol tidak terunduh dan plugin gagal — catat versi, coba ISF manual.
- **Hibernation/pagefile:** memori bisa memuat sisa sesi lama; jangan anggap semua proses aktif.
- **Timestamp timezone:** banyak artefak menyimpan UTC, sebagian lokal; jangan campur tanpa normalisasi.
- **Timestomping:** timestamp file bisa dimanipulasi; cek $STANDARD_INFORMATION vs $FILE_NAME,
  dan gunakan artefak eksekusi (Prefetch/Amcache) sebagai pembanding.
- **Log terhapus:** Event 1102/104 menunjukkan log dibersihkan; cari jejak di tempat lain.
- **Disk terenkripsi:** BitLocker/LUKS butuh kunci; jangan menebak, minta recovery key resmi.
- **Cloud/VM:** snapshot dan log cloud punya waktu berbeda; sertakan audit log bila tersedia.

## Kriteria selesai

- [ ] Hash dan chain of custody tercatat untuk semua bukti.
- [ ] Analisis berjalan di salinan; media asli tidak berubah.
- [ ] Timeline memuat sumber dan timestamp ternormalisasi (UTC).
- [ ] Setiap IOC punya sumber dan tingkat keyakinan; inferensi dipisah dari fakta.
- [ ] Laporan bisa direproduksi dengan perintah/versi tool yang dicantumkan.

## Sumber

- Volatility 3 — Windows Tutorial:
  https://volatility3.readthedocs.io/en/stable/getting-started-windows-tutorial.html
  (dibuka 2026-12-21) — `python3 vol.py -f <image> windows.pslist`, symbol PDB/ISF.
- NIST SP 800-86 — Guide to Integrating Forensic Techniques into Incident Response:
  https://csrc.nist.gov/pubs/sp/800/86/final (dibuka 2026-12-21) — proses forensik dan sumber data.
- Eric Zimmerman — KapeFiles `EvidenceOfExecution.tkape`:
  https://github.com/EricZimmerman/KapeFiles/blob/master/Targets/Compound/EvidenceOfExecution.tkape
  (dibuka 2026-12-21) — target Prefetch/Amcache/Shimcache.
- Triage internal: `references/forensics-triage.md`.
