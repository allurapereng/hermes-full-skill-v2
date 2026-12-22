---
name: hx-m-ctf-jalur
description: 'Use when CTF: jalur AD, cloud, web, forensik, pwn.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [ctf, wargame, adcs, esc1, container-escape, forensics, router]
triggers: [soal CTF, pilih jalur CTF, AD CS ESC1, container escape, challenge forensik]
dependencies: [kubectl, docker, adb, tcpdump, certipy]
supersedes: [competition-ad-certificate-abuse, competition-identity-windows, competition-kerberos-delegation, competition-lsass-ticket-material, competition-dpapi-credential-chain, competition-relay-coercion-chain, competition-windows-pivot, competition-agent-cloud, competition-cloud-metadata-path, competition-container-runtime, competition-k8s-control-plane, competition-kernel-container-escape, competition-ssrf-metadata-pivot, competition-web-runtime, competition-websocket-runtime, competition-runtime-routing, competition-template-render-path, competition-request-normalization-smuggling, competition-graphql-rpc-drift, competition-jwt-claim-confusion, competition-oauth-oidc-chain, competition-queue-worker-drift, competition-race-condition-state-drift, competition-android-hooking, competition-ios-runtime, competition-browser-persistence, competition-reverse-pwn, competition-crypto-mobile, competition-forensic-timeline, competition-pcap-protocol, competition-custom-protocol-replay, competition-stego-media, competition-malware-config, competition-prompt-injection, competition-mailbox-abuse, competition-file-parser-chain, competition-zip-archive, competition-firmware-layout, competition-bundle-sourcemap-recovery, competition-supply-chain, competition-linux-credential-pivot]
metadata:
  hermes:
    category: security
    tags: [ctf, wargame, adcs, esc1, container-escape, forensics, router]
    related_skills: [hx-api-top10-audit, hx-poc-access-control-mint-tanpa-guard]
  hermes_meta:
    kind: router
---

# Jalur CTF: pilih kelompok, lalu satu jalur

41 jalur dari korpus CTF, dikelompokkan. Aturan main: **satu jalur pada satu waktu**, buktikan dulu tanda
kecilnya, baru melebar. Setiap jalur punya berkas referensi berisi langkahnya.

## When to use

- Soal CTF dengan artefak: tiket/Kerberos/sertifikat, metadata cloud, container, runtime web, APK/iOS, pcap, parser, firmware.
- Perlu satu jalur serang yang tepat tanpa membaca 41 skill.
- Butuh jalur yang sudah punya langkah dan jebakan per kelompok.

Bukan untuk: audit produksi umum (pakai `hx-api-top10-audit`/`hx-poc-*`) atau tugas satu perintah.

## Pilih kelompok

| Tanda awal | Kelompok | Berkas |
|---|---|---|
| tiket/Kerberos, sertifikat AD, LSASS, DPAPI, relay | AD & Windows | `references/ad-windows.md` |
| metadata cloud, K8s, container escape, SSRF ke metadata | Cloud & container | `references/cloud-container.md` |
| runtime browser, websocket, routing, template, smuggling, GraphQL/RPC, JWT/OIDC, race | Web runtime | `references/web-runtime.md` |
| APK/iOS, hooking, persistensi browser, pwn biner | Mobile & desktop | `references/mobile-desktop.md` |
| timeline, pcap, protokol kustom, stego, malware config, prompt injection, mailbox | Forensik | `references/forensik.md` |
| parser file, zip, firmware, sourcemap | Parsing & arsip | `references/parsing-arsip.md` |
| rantai pasok, kredensial Linux | Supply chain & Linux | `references/supply-linux.md` |

Di dalam berkas: tiap jalur punya `## <nama>` + pemicu + langkah. Baca hanya jalur yang tandanya cocok.

## Prasyarat

- Sandbox/orkestrator CTF aktif; catat asumsi host, kepemilikan node, dan prioritas bukti dulu.
- `kubectl`/`docker`/`adb`/`tcpdump` sesuai kelompok (`command -v <biner>`).
- Satu berkas catatan bukti (`bukti.md`): perintah, keluaran, tanda yang dilihat.

## Prosedur

1. Tandai artefak yang ada, lalu pilih **satu** kelompok dari tabel.
2. Baca berkas kelompok, ambil satu jalur yang paling cocok dengan tanda pertama.
3. Jalankan langkah jalur itu apa adanya sampai tanda kecil muncul (bukan sampai "kelihatan menang").
4. Bila tanda tidak muncul setelah 20 menit, kembali ke tabel dan pilih jalur lain — jangan memaksakan.
5. Setiap bukti (flag, token, dump) dicatat dengan perintah yang menghasilkannya, lalu disalin ke `bukti.md`.
6. Baru setelah satu jalur terbukti, melebar ke jalur yang bergantung padanya.

## Kriteria selesai

- Ada satu jalur yang terbukti dan buktinya tersimpan (keluaran perintah, bukan ringkasan).
- Setiap klaim punya perintah yang bisa diulang di sandbox yang sama.
- Bila soal selesai: flag tercatat dan langkah yang tidak terpakai dicatat agar tidak diulang.

## Jebakan

- Melebar sebelum satu jalur terbukti membuat catatan bukti bercampur dan tak bisa dipertanggungjawabkan.
- Banyak jalur bergantung pada versi (Angular, K8s, iOS) — catat versinya, jangan umumkan hasilnya.
- Jalur Windows butuh jam tersinkron (Kerberos toleran 5 menit); jalur metadata butuh 169.254.169.254 terjangkau.
- AD CS ESC1 hanya bila tiga syarat terpenuhi sekaligus (enrol low-priv, client auth, `supply subject`); satu syarat hilang = kelas ESC lain, jangan dipaksakan.
- Race condition hanya sah bila diulang beberapa kali dan selisihnya konsisten.
- Flag yang didapat dari jalur salah tetap dicatat — jangan dibuang karena "bukan rencana".

## Verifikasi

- Ulangi perintah penentu satu kali; hasil harus sama (bukan kebetulan).
- Uji kontrol: jalankan langkah pada artefak yang jelas tidak rentan → tidak boleh memberi tanda yang sama.
- Cocokkan isi `bukti.md` dengan keluaran yang benar-benar tercetak.
- Simpan 3 baris bukti (perintah, keluaran, tanda) sebelum menyebut jalur terbukti.

## Rujukan

- Tujuh berkas kelompok di atas.
- `provenance.md` — 41 sumber yang digabung + manifest arsip.

## Sumber diperiksa

- `https://ctf7.com/learn/ctf-categories` — tujuh kategori inti (web, crypto, pwn, rev, forensik, OSINT, stego) + misc; CTF modern menambah PPC, cloud, blockchain, hardware/radio, AI/LLM, ML, legal, dan KotH/attack-defense (dibuka 2026-12-21).
- `https://securelayer7.net/learn/active-directory/what-is-esc1` — ESC1 butuh tiga syarat bersamaan: low-privileged bisa enrol, template mengizinkan client authentication, dan `supply subject in request` aktif; Certipy menemukan/mengeksploitasi (dibuka 2026-12-21).
