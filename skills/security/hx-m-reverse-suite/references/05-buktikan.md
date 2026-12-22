# Tahap 5 — Buktikan & serahkan

Tujuan: mengubah temuan menjadi bukti yang bisa diulang orang lain, lalu menyerahkannya tanpa
kebocoran. "Sudah dicek" bukan bukti; perintah + keluaran + hash adalah bukti.

## Bentuk Evidence

Satu record per temuan, id berurutan (`E-001`):

```text
id: E-003
judul: Kunci AES tertanam di sub_401A20
repro: r2 -q -c 'pdf @ 0x401a20' sample | grep -A2 'movabs'
keluaran: 0x401a37  movabs rdx, 0x1122334455667788
artifact: evidence/e003-dump.txt
sha256: sha256:<64 hex>
quality: clean | packed | unreadable
```

Aturan:

- `repro` harus jalan dari case root, bukan dari ingatan.
- Artefak (dump, screenshot, pcap) disimpan di `evidence/`, hash-nya dicatat.
- `quality` jujur: hasil dari IAT sampah = `packed`, hasil dari emulasi gagal = `unreadable`.
- Tidak ada temuan tanpa evidence id; tidak ada path tanpa `path_type` (`artifact`, `source`, `external`).

Kasus lengkap butuh `scope.md` (auth.status, in-scope, network_profile), `timeline.md`, `workitems.md`,
`evidence/`. Salin dari `templates/` bila belum ada; jangan isi `auth` sendiri tanpa dasar.

## Template kasus

Berkas kasus adalah kontrak, bukan catatan bebas. Bentuk minimum:

| Berkas | Isi wajib |
|---|---|
| `scope.md` | auth.status, target in-scope, akun, larangan, batas waktu/rate, bukti izin |
| `rules.md` | yang boleh/tidak boleh dieksekusi, aturan snapshot, cara berhenti |
| `task_plan.md` | tujuan, hipotesis berurutan, kriteria selesai per langkah |
| `findings.md` | hanya temuan ber-`E-*`, plus daftar "sudah diuji dan tidak ada" |
| `progress.md` | fase sekarang, langkah berikut, penghalang |
| `timeline.md` | urutan waktu + `decision_delta` tiap pindah tahap |

Aturan: `findings.md` tidak memuat spekulasi; yang belum terbukti tinggal di `task_plan.md` sebagai
hipotesis. Entri "sudah diuji, tidak ada" tetap ditulis — mencegah pengulangan dan menutup cakupan.
`scope.md` diisi dari dokumen izin, bukan dari asumsi; `auth.status` hanya `granted` bila ada dasar.

## Review traceability

```bash
python3 scripts/review_case.py work/<case> --format markdown
python3 scripts/review_case.py work/<case> --format json
python3 scripts/review_case.py work/<case> --verify-hashes --strict
```

Fase: intake → traceability (id yatim, finding tanpa bukti) → fixity (hash artefak di dalam case root)
→ handoff. Mode `--strict` menjadikan peringatan sebagai penghalang serah. Perbaiki setiap galat, ulangi
sebelum menyerahkan. Skrip bersifat baca-saja; simpan keluaran lewat redireksi eksplisit.

## Visual

Diagram hanya untuk memperjelas alur yang sudah terbukti, bukan menutupi bagian gelap.

| Isi | Bahasa |
|---|---|
| alur proses/keputusan, arsitektur berlapis | Mermaid `flowchart TD` (pakai `LR` untuk pipeline) |
| urutan aktor-sistem | Mermaid `sequenceDiagram` (PlantUML bila butuh formal) |
| state, ER, kelas, jadwal, peta ide | `stateDiagram-v2`, `erDiagram`, `classDiagram`, `gantt`, `mindmap` |
| graf padat/dependensi | Graphviz DOT |
| tata letak khusus | SVG, sertakan sumber |

Aturan: id node ASCII, label pendek, subgraph untuk batas kepercayaan (klien/layanan/db), tanda `Assumptions`
bila masukan meragukan, sumber yang bisa diedit selalu disertakan. Render:

```bash
python3 scripts/render_diagram.py in.mmd --format svg --out out.svg
```

Berkas diagram ikut ke `evidence/` dengan hash.

## Serah terima

1. Ringkas: apa yang dibuka, fungsi kunci, jalur data, dampak, batas (apa yang **tidak** diperiksa).
2. Tautkan tiap klaim ke `E-*`; sebutkan versi alat dan arsitektur.
3. Sebutkan sisa pekerjaan (bagian belum terbaca, hook gagal, butuh perangkat).
4. Jalankan `--strict`, pastikan tanpa galat, baru kirim.
5. Simpan `report/case-review.md` + JSON di case root.

## Bahasa

Penalaran internal, pemilihan alat, dan kontrol fase: Inggris. Pesan pengguna, label bagian, laporan:
Indonesia (atau bahasa yang diminta). Label dua bahasa: Indonesia dulu, Inggris dalam kurung.

## Gerbang akhir (semua wajib)

- [ ] Setiap temuan punya `E-*` dengan perintah yang bisa diulang.
- [ ] Hash artefak cocok; `--verify-hashes --strict` lulus.
- [ ] Kontrol negatif dijalankan dan dicatat.
- [ ] Tidak ada klaim tanpa alamat/keluaran; batas cakupan ditulis.
- [ ] Diagram (bila ada) bersumber dan ter-render tanpa galat.

## Jebakan

- Menyalin keluaran ke laporan tanpa menyimpan artefak → tidak bisa diaudit.
- Hash dihitung setelah berkas diubah → fixity gagal.
- Diagram "cantik" yang memuat fungsi yang belum terbukti → menyesatkan.
- Menyerahkan tanpa `--strict` pada kasus berisi peringatan scope.
