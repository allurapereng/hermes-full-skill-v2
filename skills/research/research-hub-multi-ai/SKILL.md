---
name: research-hub-multi-ai
description: "Use when a research round needs two or more delegates."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, multi-agent, delegation, router, codex, antigravity, research-hub]
triggers: ["split this research round across codex and antigravity", "multi-ai plan", "two delegates on research artifacts", "coordinate codex and antigravity tasks"]
dependencies: [research-hub, codex-delegate, antigravity-delegate]
metadata:
  hermes:
    category: research
---

# research-hub Multi-AI Router

Router perencanaan: menulis rencana koordinasi `.coord/multi_ai_plan.md` beserta
brief per-leaf; leaf yang didukung mengeksekusi. Leaf saat ini:

- `codex-delegate`: kerja implementasi berat/berulang dengan kontrak `result.json`.
- `antigravity-delegate`: kerja mekanis sempit, non-honesty-critical, kontrak
  `agy_result_*.md`.

Delegate Gemini yang diarsipkan bukan leaf yang didukung. Pembacaan long-context,
drafting CJK, penilaian ilmiah, governance, dan review akhir tetap di model utama
kecuali operator sudah memverifikasi adapter lain.

## When to use

- Satu putaran butuh ≥2 delegate dan ≥1 tugas menyentuh artefak `.research/`,
  `.paper/`, Zotero, Obsidian, atau NotebookLM.
- Codex menyiapkan tes sementara Antigravity menerapkan transformasi metadata yang
  sudah disetujui pada subtree fixture terpisah.
- Dua tugas Codex independen menyiapkan adapter berbeda, lalu model utama
  merekonsiliasi.
- Antigravity melakukan transkripsi terbatas, lalu Codex memakai artefak terverifikasi
  itu untuk membuat laporan deterministik.

**Bukan untuk:** satu tugas Codex/Antigravity (pakai leaf-nya langsung); satu run
`research-hub auto --llm-cli ...`; pekerjaan multi-agen non-riset
(`agent-collab-workspace:agent-task-splitter`); terjemahan, drafting CJK panjang,
penilaian literatur, keamanan, governance, review akhir; tugas yang leaf-nya akan
mengedit berkas tumpang tindih secara paralel.

## Langkah kerja

1. **Preflight.** Verifikasi setiap leaf/wrapper ada; jalankan `codex --version` atau
   `agy --version`; bila rencana memanggil `research-hub`, jalankan
   `research-hub doctor`. Leaf yang tidak tersedia dicatat sebagai blocker — jangan
   diganti eksekutor yang belum diverifikasi.
2. **Tulis rencana** `.coord/multi_ai_plan.md` (atau saudara bersufiks plan-id bila
   ada rencana aktif) memakai `references/multi_ai_plan_template.md`. Setiap tugas
   mendeklarasikan: id unik + agen (`codex`/`antigravity`/`primary`), path brief,
   dependensi, kriteria sukses yang bisa diverifikasi, `result_artifact` persis +
   `result_contract`, path dalam cakupan, dan stop condition.
3. **Tulis brief non-inline** untuk tiap tugas. Leaf tidak pernah mengedit rencana
   dan tidak pernah commit/push.
4. **Rekonsiliasi.** Tunggu dependensi; baca `result_artifact` yang dideklarasikan
   (Codex: `.result.json` + diff + tes; Antigravity: `agy_result_*.md` + cek berkas/
   sentinel independen); bandingkan berkas yang benar-benar berubah dan bukti dengan
   kriteria; tolak scope drift atau klaim selesai tanpa bukti; tambahkan tugas fix-up
   baru alih-alih mengubah riwayat tugas selesai.
5. **Laporkan satu sintesis singkat** (lihat Contoh). Sebut `plan only` bila tidak ada
   yang berjalan, atau `partial` bila hasil wajib hilang/belum terverifikasi.

## Contoh

```bash
research-hub auto "TOPIC" --with-crystals --llm-cli codex
python -c "from research_hub.auto import detect_llm_cli; print(detect_llm_cli())"
```

```text
[multi-ai] plan .coord/multi_ai_plan.md (2 tasks, 1 blocker)
  outcome: partial — task t2 (antigravity) belum punya agy_result_*.md
  verified: t1 codex tests 12 passed, diff 3 files
  next: jalankan t2 ulang setelah `agy --version` sehat
```

## Edge case

- **Satu leaf hilang** → catat blocker; rencana yang hanya memakai wrapper sehat boleh
  lanjut; jangan mengarang hasil leaf.
- **`research-hub` CLI tidak ada** → jangan keluarkan perintah yang memanggilnya.
- **Rencana aktif dengan `plan_id` lain** → jangan ditimpa; tulis bersufiks plan-id.
- **Dua tugas menulis path sama** → pecah ulang kepemilikan tulis; tolak sejak rencana.
- **Hasil delegate bertentangan** → jangan diratakan; laporkan bukti terkuat dan sisa
  ketidakpastian.
- **`--llm-cli` usang** → pakai hanya CLI yang dikembalikan `detect_llm_cli()`.

## Guardrail

- Minimal dua tugas delegate per rencana router.
- JANGAN mengarang sitasi, metadata, keluaran alat, atau status selesai.
- Antigravity hanya kerja mekanis terbatas; tidak pernah mereview atau memutuskan
  hal ilmiah/governance.
- JANGAN ada kepemilikan tulis yang tumpang tindih.
- Bagikan hanya materi minimum yang diizinkan untuk penerima dan tugas itu; bila
  cakupan itu tidak bisa ditegakkan, simpan pekerjaan privat secara lokal dan
  laporkan tugas terdampak sebagai blocked.
- Persetujuan agen tidak membuktikan klaim ilmiah; cek versi sumber dan passage-nya
  langsung atau biarkan klaim belum terselesaikan.
- JANGAN memutasi pustaka remote, menimpa catatan vault, mempublikasikan, merge, atau
  menghapus tanpa gerbang manusia.

## Kriteria selesai

- Rencana + brief tertulis, tiap tugas punya `result_artifact` dan kriteria sukses.
- Setiap hasil dibaca dari artefak yang dideklarasikan, bukan dari ringkasan leaf.
- Sintesis menyebut outcome (`plan only`/`partial`/selesai), bukti, dan satu langkah
  berikutnya; commit/push dilakukan model utama.

## Detail references

- `references/multi_ai_plan_template.md` — template rencana + brief.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-hub-multi-ai/SKILL.md
  — leaf set, aturan preflight, handoff peneliti, guardrail cakupan materi.
- https://github.com/WenyuChiou/research-hub/blob/master/docs/cli-reference.md
- https://github.com/WenyuChiou/ai-research-skills/blob/main/docs/pipeline.md
