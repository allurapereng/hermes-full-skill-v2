---
name: minecraft-modpack-server
description: "Use when hosting a modded Minecraft server pack."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [gaming, minecraft, neoforge, server, modpack]
triggers:
  - "set up a modded Minecraft server from a server pack"
  - "NeoForge server install / run.sh"
  - "server pack crash, Java version, EULA"
dependencies: [Linux VPS, Java 17/21, server pack zip]
metadata:
  hermes:
    category: gaming
---

# Minecraft Modpack Server Setup

Memasang server modded dari server pack zip: NeoForge/Forge, Java, EULA, `server.properties`,
JVM, firewall, dan backup. Fokus: server naik stabil dan bisa diulang.

## When to use

- User ingin server modded dari zip server pack (CurseForge/Modrinth/launcher).
- User butuh bantuan konfigurasi NeoForge/Forge, `server.properties`, atau tuning performa.
- Server gagal start karena Java/EULA/args/memori.
- Perlu backup otomatis dan restart policy.

**Bukan untuk:** membuat modpack dari nol (bukan tugas host); server vanilla tanpa mod (lebih
sederhana, panduan Paper/vanilla); mengunduh mod berlisensi bajakan; server publik tanpa
pertimbangan keamanan.

## Prasyarat

- Linux VPS dengan RAM cukup; 8 GB sisa untuk OS.
- Java sesuai versi MC (NeoForge 2026): **1.20.5+ → Java 21**, **1.20.2–1.20.4 → Java 17**.
  Untuk 1.20.1, NeoForge menyarankan Forge.
- `unzip`, `wget/curl`, akses `sudo` untuk firewall.

## Langkah kerja

1. **Tanya preferensi dulu.** Nama/MOTD, seed, difficulty, gamemode, online-mode, jumlah
   pemain, RAM, view/simulation distance, PvP, whitelist, backup. Pakai default masuk akal
   hanya setelah user setuju.
2. **Unduh dan periksa pack.** Ekstrak ke `~/minecraft-server/server`; cari `startserver.sh`,
   installer neoforge/forge, `user_jvm_args.txt`, `mods/`. Baca script untuk loader + versi.
3. **Pasang Java yang benar.** `apt install openjdk-21-jre-headless` (atau 17); `java -version`.
4. **Instal loader.** Jalankan installer `--installServer`, atau `INSTALL_ONLY` milik pack:
   `ATM10_INSTALL_ONLY=true bash startserver.sh` / `java -jar neoforge-*-installer.jar
   --installServer`. Ini mengunduh library dan mem-patch server.
5. **EULA + pertama jalan.** `echo "eula=true" > eula.txt`; `./run.sh` (run pertama membuat
   `mods/` lalu berhenti), lalu jalankan lagi. Cek `logs/latest.log` sampai `Done (Xs)!`.
6. **Konfigurasi.** Set `server.properties` (lihat contoh), `user_jvm_args.txt`, firewall
   `ufw allow 25565/tcp`, dan launch script bersih tanpa auto-restart loop.
7. **Backup + verifikasi.** Cron backup tiap jam (rotasi 24), lalu uji start, join, dan satu
   restore. Backup sebelum update NeoForge/mod.

## Contoh

```bash
mkdir -p ~/minecraft-server && cd ~/minecraft-server
wget -O serverpack.zip "<URL>" && unzip -o serverpack.zip -d server

# NeoForge resmi: unduh installer versi yang cocok
wget https://maven.neoforged.net/releases/net/neoforged/neoforge/21.4.111-beta/neoforge-21.4.111-beta-installer.jar
cd server
java -jar ../neoforge-21.4.111-beta-installer.jar --installServer
echo "eula=true" > eula.txt

# user_jvm_args.txt: -Xms12G -Xmx24G -XX:+UseG1GC ...
./run.sh    # pertama: buat mods/ lalu berhenti; jalankan lagi
```

```properties
motd=\u00a7b\u00a7lServer Name \u00a7r\u00a78| \u00a7aModpack Name
server-port=25565
online-mode=true
enforce-secure-profile=true
difficulty=hard
allow-flight=true
spawn-protection=0
max-tick-time=180000
enable-command-block=true
view-distance=10
simulation-distance=6
```

```bash
# verifikasi
pgrep -fa neoforge || pgrep -fa minecraft
tail -f ~/minecraft-server/server/logs/latest.log
sudo ufw status | grep 25565
```

## Edge case

- **EULA belum diterima.** Server berhenti dengan pesan EULA; set `eula=true` (persetujuan
  user, bukan dipaksa).
- **Java salah versi.** Gejala `UnsupportedClassVersionError`; cek tabel versi di atas.
- **Run pertama lambat/“Can't keep up”.** Normal saat worldgen awal; tunggu, jangan restart
  berulang.
- **`allow-flight=true` wajib** untuk mod dengan jetpack/terbang, atau pemain ditendang.
- **online-mode=false** untuk LAN: set `enforce-secure-profile=false` juga, kalau tidak
  klien ditolak. Jangan pakai di server publik (auth bisa dipalsukan).
- **`startserver.sh` auto-restart.** Bikin launch script sendiri agar tidak loop saat crash.
- **Mod client-side** (shader/UI) di server bisa bikin crash; coba hapus bertahap.
- **RAM berlebih.** Sisakan ≥8 GB untuk OS; `-Xmx` terlalu besar = swapping.
- **Update tanpa backup.** Selalu backup world + mods sebelum update NeoForge/mod.
- **Env var pack** (mis. ATM10): `ATM10_JAVA`, `ATM10_RESTART`, `ATM10_INSTALL_ONLY`.
- **Mengganti seed.** Hapus `world/` (setelah backup) lalu start; peringatkan user.

## Guardrail

- Jangan mengunduh mod dari sumber tidak tepercaya; rekomendasikan CurseForge/Modrinth.
- Jangan membuka firewall ke publik tanpa persetujuan user; sebutkan port dan risikonya.
- Jangan menonaktifkan online-mode di server yang terbuka ke internet tanpa peringatan.
- Jangan memaksa `eula=true` kecuali user menyetujui EULA.
- Jangan menghapus world/backup tanpa konfirmasi.

## Kriteria selesai

- [ ] Server start sampai `Done (Xs)!` di log dan proses hidup.
- [ ] `server.properties` sesuai preferensi (online-mode, flight, tick time).
- [ ] Port terbuka dan bisa diuji dari klien.
- [ ] Backup terjadwal ada dan minimal satu restore sudah diuji.
- [ ] Versi Java cocok dan tidak ada error loading mod.

## Verifikasi

- `pgrep -fa neoforge` atau `pgrep -fa minecraft` untuk memastikan proses.
- `tail -f ~/minecraft-server/server/logs/latest.log` sampai `Done`.
- Uji koneksi dari Multiplayer dengan IP:25565.

## Sumber

- https://docs.neoforged.net/user/docs/server/ — dibuka 2026-12-21
- https://docs.neoforged.net/user/docs/ — dibuka 2026-12-21 (tabel Java)
