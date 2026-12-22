---
name: ctf-sandbox
description: "Use when running CTF work in an isolated sandbox."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, ctf, sandbox, lab, isolation, docker]
triggers:
  - "kerjakan challenge ctf"
  - "setup lab ctf terisolasi"
  - "awd / ctf multi-tipe"
dependencies: [docker, python3, pwntools, gdb, checksec]
metadata:
  hermes:
    category: security
    tags: [ctf, sandbox, lab-isolation]
    related_skills: [ctf-sandbox-orchestrator, hx-m-reverse-suite, hajar-web]
---

# CTF Sandbox

Gerbang masuk untuk pekerjaan CTF/lab: pastikan target terisolasi, tidak ada jalur keluar ke
internet atau jaringan nyata, lalu jalankan siklus challenge (analisis → eksploit → verifikasi flag)
di dalam sandbox. Ini pintu, bukan router kedua: untuk orkestrasi banyak challenge, teruskan ke
`ctf-sandbox-orchestrator`.

## When to use

- Mengerjakan challenge CTF (pwn, web, reverse, crypto, forensics) di mesin sendiri.
- Perlu menyiapkan lab lokal untuk latihan atau AWD (attack-defense) dengan jaringan tertutup.
- "CTF" disebut tetapi belum jelas apakah target nyata — perlu gerbang otorisasi sebelum eksekusi.
- Bukan untuk: engagement pentest nyata (pakai `hajar-web` / `hajar-kontrak` dengan scope tertulis);
  menguji layanan produksi; memakai flag orang lain atau menyerang tim lain di AWD.

## Pagar & batas

- **Target nyata ≠ CTF.** Jika target punya IP publik di luar platform event, berhenti dan minta scope
  tertulis. Challenge yang diselenggarakan di platform event mengikuti aturan event itu.
- Sandbox harus tanpa akses internet keluar (`--network none` atau network `--internal`), kecuali
  langkah unduh dependensi yang diizinkan dan dicatat.
- Jangan menjalankan challenge yang tidak tepercaya di host; isolasi container/VM dengan batas CPU/RAM/PID.
- Flag: simpan di catatan, kirim hanya ke portal event. Jangan menyentuh flag tim lain di AWD.
- Hapus container setelah selesai (`docker rm -f`) dan jangan biarkan port terbuka di `0.0.0.0`.

## Langkah kerja

1. **Gerbang otorisasi.** Tentukan: event/penyelenggara, aturan, apakah target lokal atau publik.
   Tulis satu baris "scope: challenge X, host Y, boleh menyerang Z". Tanpa itu, jangan lanjut.
2. **Buat sandbox.** Jaringan internal tanpa internet, lalu container target dan container kerja
   terpisah di jaringan yang sama.
3. **Verifikasi isolasi.** Dari container kerja: `curl -m 3 https://example.com` harus gagal;
   `ip route` tidak punya default gateway; `docker network inspect` menunjukkan `Internal: true`.
4. **Siapkan alat.** `file`, `checksec --file=`, `strings`, `objdump`, gdb+pwntools, python3.
   Untuk challenge web: proxy lokal, curl, browser di container terpisah.
5. **Analisis.** Tentukan bentuk input, mitigasi (NX/PIE/canary/RELRO), dan primitif yang tersedia.
   Tulis hipotesis eksploit dan hasil tiap percobaan di catatan.
6. **Eksekusi.** Jalankan eksploit di container kerja ke target di jaringan internal. Jangan arahkan
   ke host luar. Rekam perintah dan output (proof).
7. **Verifikasi flag.** Submit ke portal, catat status diterima. Bila gagal, ulangi diagnosis —
   jangan menebak.
8. **AWD (bila ada):** patching sesuai SLA, rotasi flag, jangan menyerang tim lain di luar aturan,
   catat perubahan dan waktu. Pertahankan bukti (log).
9. **Tutup.** `docker rm -f` semua container challenge, hapus jaringan uji, simpan writeup.

## Contoh

```bash
# 1) jaringan lab tertutup + target
docker network create --internal ctfnet
docker run -d --name target --network ctfnet --cpus 2 --memory 1g \
  --pids-limit 512 --cap-drop ALL --security-opt no-new-privileges target-img

# 2) container kerja tanpa internet, alat dasar
docker run --rm -it --network ctfnet --cpus 2 --memory 2g \
  --tmpfs /tmp:rw,size=256m -v "$PWD/work:/work" -w /work ctf-tools bash

# 3) bukti isolasi dari dalam container kerja
curl -m 3 https://example.com; echo "exit=$?"   # harus gagal
ip route                                          # tanpa default gateway

# 4) triase biner
file ./chall && checksec --file=./chall
```

```bash
# 5) challenge yang butuh dependensi: unduh di luar sandbox, catat versi, lalu mount
docker run --rm -v "$PWD/dl:/dl" curlimages/curl -sSLo /dl/libc.so.6 https://...  # izin lab saja
```

## Edge case

- **Challenge butuh kernel exploit / privileged:** container tidak cukup; pakai VM sekali pakai dengan
  snapshot, jaringan host-only. Jangan memberi `--privileged` di host kerja.
- **Flag per-tim dan waktu habis:** catat flag + timestamp; AWD mengharuskan rotasi; jangan memakai
  flag lama setelah rotasi.
- **Arsitektur beda (32-bit/ARM):** pasang qemu-user atau image multi-arch; pastikan libc cocok.
- **Challenge web dengan callback keluar:** butuh URL publik — gunakan tunnel terpisah yang diizinkan
  event, dan catat; jangan buka jaringan sandbox penuh.
- **Service worker / port bentrok:** publikasikan port hanya ke `127.0.0.1`, bukan `0.0.0.0`.
- **Flag tidak diterima:** periksa format, newline, dan apakah event memakai flag dinamis.

## Kriteria selesai

- [ ] Scope/aturan event tercatat sebelum eksekusi.
- [ ] Sandbox terbukti terisolasi (curl keluar gagal, network internal, batas resource).
- [ ] Setiap challenge punya catatan: analisis, percobaan, bukti output, status flag.
- [ ] Tidak ada serangan ke target di luar challenge; tidak ada flag tim lain.
- [ ] Semua container dihapus; writeup tersimpan.

## Sumber

- NotHoly — How to Create an Isolated Docker Network for Your Lab:
  https://notholy.com/en/blog/how-to-create-an-isolated-docker-network-for-labs (dibuka 2026-12-21) —
  network tanpa internet, publikasi hanya loopback, verifikasi.
- Docker — None network driver: https://docs.docker.com/engine/network/drivers/none/ (dibuka 2026-12-21) —
  `--network none`, hanya loopback di dalam container.
- Docker — Internal bridge networks: https://docs.docker.com/engine/network/drivers/bridge/#options
  (dirujuk dari panduan di atas, 2026-12-21).
- Orkestrasi multi-challenge: skill `ctf-sandbox-orchestrator`.
