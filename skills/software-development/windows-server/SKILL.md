---
name: windows-server
description: "Use when administering Windows Server via PowerShell."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - windows-server
  - powershell
  - iis
  - active-directory
triggers:
  - provisioning atau konfigurasi Windows Server 2019/2022
  - pasang role IIS/AD/DNS/DHCP atau kelola update
  - baca Event Log dan jadwalkan tugas administratif
dependencies:
  - Administrator account
  - PowerShell 5.1+
  - WinRM/RDP
metadata:
  hermes:
    category: software-development
---

# Windows server

## When to use

- "pasang IIS dan bind situs di Windows Server" — role + site + app pool.
- "buat user AD dan masukkan ke group" atau "audit Group Policy".
- "cek kenapa server restart" — Event Log 6008 / failed logon 4625.
- "jadwalkan patching mingguan" — PSWindowsUpdate + Scheduled Task.

Bukan untuk: manajemen workstation Windows 10/11 (pakai skill Windows client), Linux server (pakai `user-management`/`systemd`), atau Azure resource provisioning (pakai skill Azure).

## Alur kerja

1. Konfirmasi host target, versi (2019/2022), dan apakah Desktop Experience atau Server Core; siapkan snapshot/backup sebelum mutasi.
2. Cek role terpasang: `Get-WindowsFeature` / `Get-WindowsFeature | Where-Object Installed`.
3. Pasang role yang diminta dengan `Install-WindowsFeature -Name … -IncludeManagementTools`.
4. Konfigurasi layanan (IIS site/binding/app pool, AD user/group, DNS/DHCP) dan catat nilai yang dipakai.
5. Untuk update: cek `Get-WindowsUpdate`, pasang sesuai kategori, verifikasi `Get-WUHistory`.
6. Untuk troubleshooting: pakai `Get-WinEvent -FilterHashtable` dengan log/level/id dan rentang waktu.
7. Ekspor bukti ke CSV dan periksa hasilnya; jangan hapus log.
8. Bila menyentuh AD/DNS, verifikasi ulang dengan query balik (`Get-ADUser`, `Resolve-DnsName`).

```powershell
Get-WindowsFeature | Where-Object Installed | Select-Object Name, InstallState
Install-WindowsFeature -Name Web-Server -IncludeManagementTools
Get-WinEvent -FilterHashtable @{LogName='System'; Id=6008} | Select-Object -First 5 TimeCreated, Message
```

## Peta topik

- Prerequisites
- PowerShell Administration Essentials
- Server Roles and Features
- IIS Web Server Setup
- Active Directory Basics
- Windows Update Management
- Event Log Analysis
- Scheduled Tasks
- Troubleshooting
- Related Skills
- Limitations

## Aturan kerja

- Provisioning or configuring Windows Server 2019/2022 instances
- Setting up IIS websites, application pools, and bindings
- Managing Active Directory users, groups, and Group Policy
- Automating administrative tasks with PowerShell
- Reviewing Windows Event Logs for troubleshooting
- Applying and managing Windows Updates on servers
- Administrator account on the target server
- PowerShell 5.1+ (built-in) or PowerShell 7+ installed
- Remote Desktop or WinRM access configured
- Windows Server 2019 or 2022 (Desktop Experience or Server Core)
- `linux-administration` -- Cross-platform comparison and hybrid management
- `ssh-configuration` -- SSH access for Windows OpenSSH Server
- `user-management` -- Parallel concepts for Linux user/group management
- `systemd-services` -- Linux equivalent of Windows Services and Task Scheduler
- `performance-tuning` -- Performance monitoring and optimization patterns
- Infrastructure commands can disrupt services: confirm target host/scope and have backups/snapshots before mutating state.

## Perintah kunci

```powershell
# List all available roles and features
Get-WindowsFeature

# Install IIS with management tools
Install-WindowsFeature -Name Web-Server -IncludeManagementTools

# Install Active Directory Domain Services
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools

# Install DNS Server
Install-WindowsFeature -Name DNS -IncludeManagementTools

# Install DHCP Server
Install-WindowsFeature -Name DHCP -IncludeManagementTools

# Install File Server with deduplication
Install-WindowsFeature -Name FS-FileServer, FS-Data-Deduplication

# List installed features only
Get-WindowsFeature | Where-Object Installed | Select-Object Name, InstallState

# Remove a feature
Uninstall-WindowsFeature -Name Telnet-Client
```
```powershell
# Install the PSWindowsUpdate module (from PowerShell Gallery)
Install-Module -Name PSWindowsUpdate -Force

# Check for available updates
Get-WindowsUpdate

# Install all available updates (auto-reboot if needed)
Install-WindowsUpdate -AcceptAll -AutoReboot

# Install only critical and security updates
Install-WindowsUpdate -Category "Security Updates","Critical Updates" -AcceptAll

# View update history
Get-WUHistory | Select-Object -First 20 Title, Date, Result

# Schedule weekly patching in an approved maintenance window
$action  = New-ScheduledTaskAction -Execute "powershell.exe" `
  -Argument "-NoProfile -Command Install-WindowsUpdate -AcceptAll -AutoReboot"
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 2am
Register-ScheduledTask -TaskName "WeeklyPatching" -Action $action -Trigger $trigger -User "SYSTEM" -RunLevel Highest

# WSUS configuration via Group Policy (registry keys)
# HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate
# WUServer = http://wsus.corp.example.com:8530
# WUStatusServer = http://wsus.corp.example.com:8530
```
```powershell
# View the 50 most recent System log errors
Get-EventLog -LogName System -EntryType Error -Newest 50

# Search for specific event IDs (e.g., unexpected shutdowns = 6008)
Get-EventLog -LogName System -InstanceId 6008

# Use Get-WinEvent for advanced filtering (newer cmdlet)
Get-WinEvent -FilterHashtable @{
    LogName   = 'Application'
    Level     = 2   # Error
    StartTime = (Get-Date).AddDays(-1)
} | Select-Object TimeCreated, Id, Message -First 20

# Search Security log for failed logons (Event ID 4625)
Get-WinEvent -FilterHashtable @{
    LogName = 'Security'
    Id      = 4625
} | Select-Object TimeCreated, @{N='Account';E={$_.Properties[5].Value}}, @{N='Source';E={$_.Properties[19].Value}} -First 30

# Export events to CSV for analysis
Get-WinEvent -FilterHashtable @{ LogName='System'; Level=1,2 } |
  Export-Csv -Path C:\Logs\system-errors.csv -NoTypeInformation

# Clearing logs destroys evidence; export and verify retention approval first.
# Clear-EventLog -LogName Application

# Set maximum log size
Limit-EventLog -LogName Application -MaximumSize 512MB -OverflowAction OverwriteAsNeeded
```

## Jebakan

- **`Get-EventLog` hanya untuk log klasik**; untuk filter lanjutan/rentang waktu pakai `Get-WinEvent -FilterHashtable`.
- **Event ID 6008** = unexpected shutdown, bukan bukti penyebab; korelasikan dengan log lain.
- **`Install-WindowsFeature` di Server Core** tidak punya GUI management tools; `-IncludeManagementTools` tidak berguna/ditolak.
- **Reboot tertunda** membuat role/update gagal atau tampak tidak terpasang; cek `Get-WindowsFeature` setelah reboot.
- **WSUS via registry** butuh key policy yang benar (`WUServer`, `WUStatusServer`) dan restart `wuauserv`.
- **Clear-EventLog menghapus bukti**; ekspor dan simpan persetujuan retensi dulu.
- **Mengubah AD/DNS tanpa snapshot** berisiko tinggi; siapkan rollback.
- **Cmdlet `*-AD*`** butuh modul RSAT/AD PowerShell yang mungkin belum terpasang.

## Guardrail

- Konfirmasi host/scope sebelum mutasi; siapkan backup/snapshot.
- Jangan menghapus log atau mengubah kebijakan audit tanpa persetujuan.
- Jangan menjalankan `Install-WindowsUpdate -AutoReboot` di jam produksi tanpa jendela perawatan.
- Jangan menerapkan perubahan AD/DNS tanpa verifikasi balik dan rencana rollback.
- Jangan menonaktifkan firewall/defender sebagai "workaround".

## Kriteria selesai

- [ ] Host, versi, dan mode instalasi terkonfirmasi.
- [ ] Role/layanan terpasang dan terverifikasi dengan `Get-WindowsFeature`/query balik.
- [ ] Update terpasang dan tercatat di `Get-WUHistory`.
- [ ] Event Log diekspor ke CSV dan temuan dikutip.
- [ ] Perubahan dapat di-rollback (snapshot/backup).

## Sumber

- `https://learn.microsoft.com/en-us/powershell/module/servermanager/install-windowsfeature` — `Install-WindowsFeature` dan parameter management tools.
- `https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent` — `Get-WinEvent` dan `-FilterHashtable`.
- `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-domain-services` — dasar AD DS dan role terkait.
- `https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/windows-commands` — referensi perintah Windows Server.

## Rujukan

- references/asli.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
