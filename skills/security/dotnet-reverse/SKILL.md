---
name: dotnet-reverse
description: "Use when reverse .NET/C#: dnSpy, ILSpy, de4dot."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse, dotnet, csharp, dnspy, ilspy]
triggers:
  - "reverse biner .NET / C# assembly"
  - "buka ConfuserEx / SmartAssembly dengan de4dot"
  - "patch IL dnSpy atau ilspycmd"
dependencies: [ilspycmd, dnSpyEx, de4dot, dnlib, dotnet]
metadata:
  hermes:
    category: security
    tags: [reverse, dotnet, csharp]
    related_skills: [ghidra-reverse, re-charter, malware-analysis]
---

# .NET / C# — spesifikasi kerja reverse

## When to use

- Target adalah assembly .NET (PE dengan header CLR, `.exe`/`.dll`) dan perlu dibaca, di-deobfuscate, atau di-patch.
- Menganalisis toolchain Sharp* (Rubeus, SharpHound, SharpShell) atau loader/info-stealer/RAT .NET.
- Perlu membongkar ConfuserEx / SmartAssembly / Babel / Eazfuscator / .NET Reactor, atau mengubah satu keputusan di IL.

Bukan untuk: biner native tanpa CLR (pakai `ghidra-reverse` atau `re-charter`); APK Android murni (pakai `re-charter`); analisis malware defensif yang butuh isolasi ketat (pakai `malware-analysis`).

## ACTION REQUIRED (kerjakan setelah membaca)

1. `NOW`: pastikan target .NET terkelola lewat DIE/`file`/header CLR — kalau bukan, SWITCH ke `ghidra-reverse`/`re-charter`.
2. `NOW`: kalau terindikasi obfuscator, jalankan `de4dot` dulu, simpan hasil `*-clean.exe`, dan **simpan sampel asli**.
3. `NEXT`: dnSpyEx (atau dnSpy MCP / `ilspycmd`) untuk statik: telusuri C# + **tampilan IL** untuk keputusan penting.
4. `ACT`: kalau butuh string/C2, debug dinamis; kalau perlu mengubah logika, **patch IL** lebih dulu daripada recompile C#.
5. Akhiri tahap dengan 3–6 item menu langkah berikutnya (termasuk ekspor laporan).

## Cakupan pemakaian

Prioritaskan skill ini bila tugas menyentuh:

- Identifikasi dan reverse artefak .NET / C# (PE terkelola / `.exe` / `.dll`).
- Analisis toolchain red team Sharp* (Rubeus, SharpHound, SharpShell, dsb.).
- Deobfuscation ConfuserEx / SmartAssembly / Babel / Eazfuscator / .NET Reactor.
- Reverse loader / info-stealer / RAT .NET: dekripsi dan logika C2.
- Patch program C# (ubah keputusan, konstanta, keygen).
- Lapisan Mono/Unity terkelola sebelum IL2CPP (catatan: hasil IL2CPP adalah native — pakai `re-charter`).

Kalau target native murni (C/C++/Go/Rust tanpa CLR), pakai `ghidra-reverse`, `ida-reverse`, atau `re-charter`.

## Prinsip inti

- **Kenali dulu, baru bedah**: pastikan .NET terkelola (header CLR + stream `#~` / `#Strings` + `mscoree` `_CorExeMain`) sebelum memilih dnSpy alih-alih IDA.
- **IL sebelum C#**: decompiler C# dnSpyEx kehilangan/mendistorsi informasi (state machine kompiler, async/await, yield); keputusan penting dan patch wajib di **IL editor**, C# hanya untuk baca cepat.
- **de4dot lebih dulu**: pada sampel ter-obfuscate, `de4dot` satu putaran sebelum analisis statik; kalau tidak, string dan alur kontrol kacau.
- **Integrasi MCP**: bila dnSpy MCP (`dnspy_*`) terdaftar, utamakan decompile / inspeksi IL lewat MCP agar tidak bolak-balik GUI.
- **Bukti di disk**: hasil deobfuscate, config/C2/key, dan diff patch harus tersimpan.

## Pemetaan toolchain

| Kebutuhan | Utama | Catatan |
|---|---|---|
| Dekompilasi + debug + patch | **dnSpyEx** | Satu-satunya GUI dengan IL editor; dnSpy lama berhenti dikembangkan, pakai cabang Ex |
| CLI / headless | **ILSpy** (`ilspycmd`) | Batch dan skrip, Linux/macOS |
| Deobfuscate | **de4dot** | Default untuk ConfuserEx keluarga, SmartAssembly, dll. |
| Identifikasi obfuscator | **Detect It Easy (DIE)** / `file` | Kenali dulu sebelum memilih argumen de4dot |
| Operasi IL terprogram | **dnlib** | Skrip C# untuk ubah metadata / dekripsi string |
| Operasi AI langsung | **dnSpy MCP** | `dnspy_decompile`, `dnspy_inspect_il`, dst. |

> Prasyarat: Windows dengan dnSpyEx + de4dot (choco atau rilis); Linux/macOS memakai `ilspycmd` + runtime `dotnet`. Matriks instalasi ada di `references/sharp-tools.md`.

## Routing pemicu

Masuk skill ini bila user menyebut:

- ".NET / C# binary reverse" / "decompile program C#"
- "analisis dnSpy" / "patch dnSpyEx"
- "ConfuserEx / SmartAssembly / Babel deobfuscate"
- "analisis tool Sharp*" (Rubeus / SharpHound / SharpShell)
- ".NET malware / loader / info-stealer reverse"
- "patch program C# / keygen / ubah keputusan"

## Kapan keluar

- Game Unity hasil IL2CPP → `re-charter` (IL2CPP native, bukan dnSpy).
- Artefak NativeAOT → `re-charter`.
- PE native tanpa CLR → `ghidra-reverse`.
- Perlu migrasi simbol/fungsi massal antar versi → skill diff biner (`ghidra-reverse`).
- Perlu diagram jalur serangan → alat diagram terpisah.

## Konteks routing

**Hulu**: skill routing utama.
**Hilir**:
- IL2CPP / NativeAOT (native) → `re-charter`
- Analisis segmen native `.so`/`.dll` → `ghidra-reverse`
- Operasi AI atas dnSpy → daftarkan dnSpy MCP (lihat `references/sharp-tools.md`)

**Modul sejawat**:
- `re-charter` (garis besar bahasa terkompilasi)
- `re-charter` untuk Xamarin/MAUI Android bila perlu lapisan C#

## Referensi

- `references/obfuscators.md` — ConfuserEx / SmartAssembly / Babel / Eazfuscator / .NET Reactor + bypass anti-tamper.
- `references/common-workflow.md` — alur lengkap, keandalan patch IL, ekstraksi dekripsi string, pengenalan state machine.
- `references/sharp-tools.md` — analisis tool Sharp*, matriks instalasi, integrasi dnSpy MCP.
- `references/bagian-7.md` — alur kerja enam tahap.

## Perintah kunci

1. Dekompilasi cepat ke C# (headless)

```bash
ilspycmd target.dll -o /tmp/out-cs && ls /tmp/out-cs | head
```

2. Deobfuscate sampel dan bandingkan ukuran/string

```bash
de4dot target.exe -o target-clean.exe && ls -l target*.exe && strings -el target-clean.exe | head
```

3. Lihat IL satu method (dnSpyEx: klik kanan → Edit IL Instructions)

```bash
ilspycmd -il target.dll 2>/dev/null | sed -n '1,40p'
```

## Jebakan

- **Single-file bundle**: aplikasi .NET 5+ bisa dibungkus jadi satu executable (`PublishSingleFile`, kompresi Brotli); `ilspycmd` bisa membukanya, tetapi kalau gagal ekstrak bundel dulu lalu buka assembly hasil.
- **Patch IL vs C#**: recompile C# mengubah lebih banyak daripada satu keputusan; patch IL menjaga sisa IL utuh — bandingkan hash sebelum/sesudah dan simpan diff.
- **Anti-tamper**: de4dot bisa gagal pada anti-tamper/VM-protected; catat kegagalan, coba mode `-p`/`--dont-rename`, jangan menyimpulkan "tidak bisa di-deobfuscate" setelah satu percobaan.
- **Nama acak**: setelah rename, jangan andalkan nama; pakai RVA/offset dan string serta XREF.
- **IL2CPP/NativeAOT bukan .NET terkelola**: keduanya native; pindah skill, jangan buang waktu di dnSpy.

## Kriteria selesai

- [ ] Identitas CLR terkonfirmasi (atau sudah SWITCH keluar).
- [ ] Sampel ter-obfuscate sudah de4dot / setara sebelum analisis dalam.
- [ ] Logika kunci diverifikasi di tampilan IL (bukan hanya pseudo-C#).
- [ ] Artefak (sampel bersih / config / patch diff) tersimpan dan bisa direproduksi.
- [ ] Menu langkah berikutnya atau jalur laporan diberikan.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://github.com/icsharpcode/ILSpy — decompiler .NET dengan `ilspycmd`.
- https://github.com/dnSpyEx/dnSpy — cabang dnSpyEx (IL editor + debugger).
- https://github.com/de4dot/de4dot — deobfuscator .NET.
- https://github.com/0xd4d/dnlib — pustaka baca/tulis metadata dan IL.
