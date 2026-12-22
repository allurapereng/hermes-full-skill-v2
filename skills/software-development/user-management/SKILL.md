---
name: user-management
description: "Use when managing Linux users, groups and sudo access."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- linux
- sysadmin
- users
- sudo
triggers:
- membuat/mengubah/menghapus user Linux
- mengatur grup dan sudoers
- audit akun dan aging password
dependencies:
- shadow-utils
- libpam-modules
- sudo
metadata:
  hermes:
    category: software-development
---

# User management

## When to Use

Gunakan skill ini untuk akun lokal di server Linux.

- Membuat user baru (login, service account, atau kontraktor dengan tanggal kedaluwarsa).
- Mengubah user: shell, home, grup tambahan, kunci/unlock, aging password, atau menghapus akun.
- Mengatur hak akses berbasis grup atau sudoers.d, atau mengaudit akun dan pemakaian sudo.

- Bukan untuk: manajemen user aplikasi/SaaS (Keycloak, database, panel hosting), distribusi SSH key saja (`ssh-configuration`), atau administrasi penuh Active Directory di domain controller; bukan juga untuk mengubah akun milik layanan cloud."

## Alur kerja

1. Pastikan host/scope dan siapkan backup atau snapshot: `/etc/passwd`, `/etc/group`, `/etc/shadow`, `/etc/sudoers`, `/etc/sudoers.d/`.
2. Cek dulu kondisi sekarang: `id jsmith`, `getent passwd jsmith`, `getent group developers`.
3. Tentukan jenis akun: login biasa (`-m -s /bin/bash`), service (`-r -s /usr/sbin/nologin`), atau sementara (`-e YYYY-MM-DD`).
4. Buat/ubah akun; untuk grup pakai `usermod -aG` agar grup lama tidak hilang.
5. Untuk sudo, tulis file terpisah di `/etc/sudoers.d/<nama>` lalu validasi `visudo -cf`.
6. Atur aging (`chage`) dan paksa ganti password bila akun diserahkan ke orang lain.
7. Verifikasi: `id`, `getent`, `sudo -l -U`, `chage -l`, dan uji login.
8. Deprovision: kunci (`usermod -L`), akhiri sesi (`loginctl terminate-user`), cek authorized_keys, baru `userdel -r` bila disetujui.

## Perintah kunci

```
# Create a user with home directory, default shell, and comment
useradd -m -s /bin/bash -c "Jane Smith" jsmith

# Set the user's password interactively
passwd jsmith

# Create a user with a specific UID and primary group
useradd -m -s /bin/bash -u 1500 -g developers -c "Deploy Account" deploy

# Create a system account (no home, no login shell) for running services
useradd -r -s /usr/sbin/nologin -d /opt/myapp -c "MyApp Service Account" myapp

# Create a user with an expiration date (contractor access)
useradd -m -s /bin/bash -e 2025-12-31 -c "Contractor - Bob Lee" blee

# Create user and add to multiple supplementary groups at creation time
useradd -m -s /bin/bash -G docker,developers,ssh-users -c "Dev User" devuser
```
```
# Add a user to a supplementary group (preserving existing groups with -a)
usermod -aG sudo jsmith
usermod -aG docker,developers jsmith

# Change the user's login shell
usermod -s /bin/zsh jsmith

# Change the user's home directory and move existing files
usermod -d /home/jsmith-new -m jsmith

# Lock the password only; SSH keys/other authentication may still work.
# Full deprovisioning requires separately reviewing expiry, sessions and keys.
usermod -L jsmith

# Unlock a user account
usermod -U jsmith

# Set an account expiration date
usermod -e 2025-06-30 blee

# Change a user's login name
usermod -l jsmith-new jsmith

# Force password change on next login
chage -d 0 jsmith

# Set password aging: min 7 days, max 90 days, warn 14 days before
chage -m 7 -M 90 -W 14 jsmith

# View password aging info
chage -l jsmith
```
```
# Remove a user and their home directory
userdel -r jsmith

# Remove a user but keep their home directory (for auditing)
userdel jsmith

# Find and reassign files owned by a deleted user (by UID)
find / -uid 1500 -exec chown newowner:newgroup {} \;
```

## Peta topik

- Prerequisites
- User Operations
- Creating Users
- Modifying Users
- Deleting Users
- Group Management
- Sudo Configuration
- /etc/sudoers.d/developers
- File Permissions and ACLs
- PAM Configuration
- LDAP / Active Directory Integration
- Bulk User Management Scripts

## Aturan kerja

- Creating and managing local user accounts on Linux servers
- Configuring sudo access with fine-grained privilege controls
- Setting up group-based access control for teams
- Integrating Linux hosts with LDAP or Active Directory for centralized auth
- Auditing user accounts, permissions, and access patterns
- Automating bulk user provisioning and deprovisioning
- Root or sudo access on the target system
- `shadow-utils` package (provides useradd, usermod, etc.) -- installed by default
- `libpam-modules` for PAM configuration
- For LDAP: `sssd`, `realmd`, `libpam-ldapd`, or `nslcd` packages
- For auditing: `auditd` package
- `linux-administration` -- General Linux server management
- `ssh-configuration` -- SSH key-based authentication for managed users
- `systemd-services` -- Service accounts and systemd user instances
- `performance-tuning` -- Resource limits per user via cgroups and ulimits
- Infrastructure commands can disrupt services: confirm target host/scope and have backups/snapshots before mutating state.

## Rujukan

- references/asli.md

## Verifikasi cepat

```bash
id jsmith
getent passwd jsmith
sudo -l -U jsmith
chage -l jsmith
visudo -cf /etc/sudoers.d/developers
loginctl list-users
ss -tnp | grep sshd   # lihat sesi SSH aktif sebelum userdel
```

## Jebakan

- `usermod -G` tanpa `-a` menghapus keanggotaan grup lain; selalu `-aG`.
- `usermod -L` hanya mengunci password; login lewat SSH key tetap bisa. Untuk memutus akses pakai `-e 1`, shell `nologin`, atau hapus authorized_keys.
- `userdel -r` gagal atau menyisakan proses bila user masih login; matikan sesi dulu.
- File di `/etc/sudoers.d/` harus milik root, mode `0440`, dan namanya tanpa titik (mis. `developers`, bukan `developers.conf`).
- Jangan mengedit `/etc/sudoers` langsung; selalu lewat `visudo` agar file tidak rusak.
- UID sistem (<1000) jangan dipakai untuk user manusia; UID user biasa mulai 1000 (atau 500 di distro lama).
- `chage -d 0` memaksa ganti password, tetapi jangan dipakai untuk akun service non-interaktif.
- `find / -uid 1500` mahal; batasi ke filesystem data, bukan seluruh root, sebelum chown massal.

## Guardrail

- Konfirmasi host dan ruang lingkup sebelum mutasi; jangan menjalankan perintah user management di host yang tidak disebut.
- Jangan menghapus user atau home directory tanpa persetujuan eksplisit; simpan arsip home bila ragu.
- Jangan memberi `NOPASSWD: ALL` kecuali diminta; batasi perintah di sudoers.d.
- Jangan mencatat atau mencetak hash password dari `/etc/shadow`.
- Jangan mengunci akun layanan yang dipakai proses berjalan; cek `ps -u` dan socket dulu.

## Kriteria selesai

- `id`/`getent` menunjukkan user dan grup yang diminta.
- `sudo -l -U <user>` menunjukkan hak yang diminta, tidak lebih.
- `chage -l <user>` menunjukkan aging/expiry sesuai permintaan.
- `visudo -cf` menyatakan file valid.
- Uji login (atau `su - <user> -c id`) memberi hasil sesuai; akun terkunci benar-benar gagal login.

## Sumber

- https://man7.org/linux/man-pages/man8/useradd.8.html
- https://man7.org/linux/man-pages/man8/usermod.8.html
- https://man7.org/linux/man-pages/man5/sudoers.5.html
- https://www.redhat.com/en/blog/linux-commands-manage-users
