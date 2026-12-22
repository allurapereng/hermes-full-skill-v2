# Tahap 1 — Unpack & identifikasi

Tujuan tahap ini: tahu **apa** yang dipegang dan buka bungkusnya. Belum membaca logika.

## Identifikasi wajib (5 menit)

```bash
sha256sum sample > sample.sha256      # ID unik, masuk Evidence
file sample                           # magic bytes, bukan ekstensi
xxd -l 64 sample                      # header vendor
readelf -h sample 2>/dev/null         # ELF: kelas, endian, entry, tipe
objdump -p sample 2>/dev/null | head  # PE: DLL/import kasar
strings -n 6 sample | head -80        # petunjuk awal: URL, path, bahasa
command -v r2 rabin2 jadx apktool binwalk upx frida   # alat yang benar-benar ada
```

Aturan: percayai `file`, bukan nama berkas. Nama `invoice.pdf` yang berawalan `MZ` adalah PE.

| Temuan `file` | Jalur |
|---|---|
| `ELF *`, `PE32*`, `Mach-O` | native → cek packer, lanjut tahap 2 |
| `Zip archive` berisi `classes.dex` | APK → bagian APK |
| `uImage`, `TRX`, `CHK`, `DLOB`, `SquashFS`, `JFFS2`, `UBI` | firmware → bagian firmware |
| `Python bytecode`, `WebAssembly`, `Java class` | bahasa → tahap 2 |
| teks/JS/minified | tahap 2 (beautify), cek sourcemap |

## Entropi & packer

```bash
binwalk -E sample            # grafik entropi (bila binwalk ada)
python3 - <<'PY'
d=open('sample','rb').read(); import math, collections
c=collections.Counter(d); n=len(d)
print('entropy', round(-sum(v/n*math.log2(v/n) for v in c.values()),3))
PY
```

| Entropi | Arti |
|---|---|
| 0.0–0.3 | padding / flash kosong |
| 0.3–0.7 | kode / string / data belum dikompres |
| 0.7–0.95 | kompresi (gzip/lzma/xz/squashfs) — normal untuk firmware |
| >0.95 | terenkripsi **atau** kompresi rapat; bukan bukti enkripsi |

Tanda packer: `UPX!`, `ASPack`, `VMProtect`, `Themida`, `MPRESS`, section `UPX0/UPX1`, entry di luar `.text`, ukuran section aneh, `.text` entropi >0.95 pada PE kecil.

```bash
upx -d sample -o sample.unpacked     # hanya UPX; cek exit code
```

Packer non-UPX: jalankan sampai OEP, dump memori, perbaiki IAT (x86 ImportREC, x64 Scylla). Bila perbaikan IAT gagal/程序 crash → **berhenti memaksa**, catat `E-iat-repair-fail`, pindah ke analisa dinamis (API breakpoint).

## APK

```bash
unzip -l app.apk | head -40                    # isi: classes*.dex, lib/, assets/
aapt dump badging app.apk | head -20           # package, activity utama, izin
jadx -d jadx_out app.apk                       # Java (butuh jadx)
apktool d app.apk -o apktool_out               # smali + resource (butuh apktool)
```

Yang dibaca lebih dulu: `AndroidManifest.xml` (activity/service/receiver/exported, izin, `android:theme` + `android:label` untuk ikon transparan), isi `lib/` (`*.so` → native), `assets/` (payload, konfigurasi, Flutter `libapp.so`).

Tanda khusus: ikon transparan/label kosong (AU), modul Magisk di dalam APK/zip (CY–DC), `curl|sh` di skrip pemasangan (AR/AS), path persistensi `service.d`/`priv-app` (AT). Catat sebagai `E-android-*`, jangan jalankan perintah destruktif.

Flutter: `libapp.so` bukan kode Java — pakai Blutter, lalu tahap 2. React Native: `index.android.bundle` → beautify.

## Firmware

Urutan alat, jangan dibalik: `binwalk v3` → `unblob` → `jefferson` (JFFS2) / `ubi_reader` (UBI) → `dd` + `unsquashfs` pada offset yang sudah dipastikan.

```bash
binwalk firmware.bin
binwalk -eM firmware.bin                 # rekursif; v2: binwalk --run-as=root -eM
unblob -d out/ --depth 10 firmware.bin
jefferson -d out/ jffs2.img
ubipick / ubireader_extract_images firmware.bin
```

Header vendor: `HDR0` TRX, `2A 23 24 5E` CHK (TP-Link), `4D 5A 4F 41` DLOB (D-Link terenkripsi), `27 05 19 56` uImage.

Gagal ekstrak ≠ terenkripsi. Ulangi dengan alat lain dulu. Bila benar terenkripsi: cari rutin dekripsi di bootloader, atau dump UART/SPI (`picocom -b 115200 /dev/ttyUSB0`, `flashrom -p ch341a_spi -r dump.bin`). Identitas perangkat: FCC ID → chipset, lalu cari CVE publik yang cocok versi.

## Arsip, dokumen, JS

```bash
7z l bundle.zip; 7z x bundle.zip -oout/          # zip/nested
unzip -o bundle.zip -d out/                      # tanpa 7z
python3 -c "import zipfile;zipfile.ZipFile('a.zip').extractall('out')"
```

Nested 5+ lapis atau nama acak = kemungkinan packer loader; catat kedalaman dan hash tiap lapis.

JS: cari `//# sourceMappingURL=`, ambil `.map` → sumber asli. Tanpa map: `npx prettier --write bundle.js` atau `js-beautify`, lanjut tahap 2.

Dokumen: OOXML (`unzip`), PDF (`pdfdetach -list`, `qpdf --qdf`), OLE/VBA (`olevba`), MSI (`msiextract`). AutoIt (`myAut2Exe`), .NET single-file (`dnSpy` langsung, bukan unpack manual).

## Gerbang tahap

- [ ] Hash SHA-256 + `file` tercatat di Evidence.
- [ ] Jenis berkas dipastikan dari magic bytes.
- [ ] Packer/kompresi dinyatakan (atau "tidak ada" dengan alasan).
- [ ] Bila unpack gagal: alat yang dicoba, keluaran galat, dan keputusan (lanjut statis apa adanya / dinamis) tercatat — bukan dilewati.

Jangan lanjut ke tahap 2 dengan bungkus masih tertutup dan tanpa catatan; analisa statis pada sampel terpack akan menghasilkan tabel import sampah.
