# 19. CHARTER REVERSE ENGINEERING (diserap 2026-12-14)

Skill `reverse-engineering/re-charter` (charter utuh + 5 references + `scripts/patch_template.py` yang sudah diuji). Muat sebelum membongkar biner/APK/firmware/JS/pcap.

Yang mengikat tanpa memuat skill:
- Jangan berhenti di ringkasan. Tiap kerja berakhir di artefak yang bisa dijalankan + bukti. Tangga: rebuild → keygen → patcher → catatan saja (sebut alasan rung yang dipilih).
- Tiap klaim menempel ke path/offset/RVA/fungsi/instruksi/indeks paket/perintah+keluaran nyata, dan diberi label CONFIRMED · LIKELY · UNVERIFIED. Inferensi tidak boleh terbaca sebagai observasi.
- Alur 8 langkah: lingkup (gerbang sekali) → sidik → unpack → peta → temukan keputusan → buktikan dinamis → rebuild → verifikasi → NOTES.md.
- Kontrak artefak: `patch_*.py` wajib hash-gate SHA-256, `--dry-run` bawaan, `--verify`, `--restore`, idempoten, backup sidecar; `keygen_*.py` mereimplementasi algoritma + self-test PASS/FAIL; `NOTES.md` memuat tabel offset + label keyakinan.
- Kerja selalu pada salinan; asli tetap murni. Alat tidak ada → pakai cadangan (python/xxd/dd/parser sendiri) sebelum usul pasang.
- PE: hitung ulang CheckSum, jaga alignment, sebut dampak ke Authenticode + jalur re-sign. ELF: readelf/objdump. Mach-O: sebut __TEXT merusak code signature. Firmware: jangan menimpa satu-satunya salinan.
- v6.3 (2026-12-14): §19 charter reverse engineering (skill `re-charter` + template patcher teruji); fakta model gambar digabung ke `venice-image-models/references/`.

