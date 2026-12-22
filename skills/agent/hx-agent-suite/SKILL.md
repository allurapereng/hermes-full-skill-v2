---
name: hx-agent-suite
description: 'Use when build, eval, or debug an agent harness.'
vendor: hers-ditulis-ulang
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Agent suite — eval, arsitektur, harness, debug

Gabungan 6 skill sejenis (arsip asli: `/root/.hermes/skills-arsip/merge-suite-20261220-123035`). Anggota: hx-agent-eval, hx-agent-introspect, hx-agent-arch-audit, hx-agent-harness, hx-agent-introspection-debugging, hx-agentic-harness.

## When to Use
- Butuh salah satu dari kelas ini: hx-agent-eval, hx-agent-introspect, hx-agent-arch-audit, hx-agent-harness, hx-agent-introspection-debugging, hx-agentic-harness.
- Mencari prosedur cepat yang sudah disatukan, bukan membuka 6 berkas terpisah.
- Agen loop, lupa tugas, menjawab salah padahal model benar di direct API, atau perlu membandingkan dua harness secara terukur.

- Bukan untuk: satu bug logika di fungsi (pakai `systematic-debugging`); benchmark publik MMLU dsb; menulis MCP server (pakai `hx-mcp-suite`); evaluasi keamanan aplikasi LLM (pakai `llm-security`).

## Alur kerja
1. Tetapkan pertanyaan: eval head-to-head, debug loop, audit arsitektur 12 lapis, rancang action space, atau audit harness.
2. Kumpulkan bukti mentah (log, payload, respons alat) sebelum menyimpulkan; konteks bisa hilang saat kompaksi, simpan ke berkas.
3. Eval: 5–10 tugas nyata, commit dipatok, worktree terpisah per agen, 3 putaran; laporan lulus%, biaya, waktu, konsistensi.
4. Debug: capture → diagnose → contain & recover → laporan; satu hipotesis satu uji; kegagalan identik 3× dilarang diulang ke-4.
5. Audit arsitektur: bekukan satu kasus gagal, jalankan kontrol direct API, periksa lapis 1→12 dengan bukti path+baris.
6. Rancang harness: action space kecil, kontrak observasi `{status,summary,next_actions,artifacts}`, kontrak pemulihan `{cause,retry_safe,stop_condition}`, batas iterasi & waktu.
7. Verifikasi dengan angka per putaran dan bukti mentah, bukan rata-rata atau klaim 'lebih bagus'.

## Perintah
```bash
# eval: worktree terpisah + judge perilaku, 3 putaran
git worktree add -f /tmp/wt-$AGEN $COMMIT && cd /tmp/wt-$AGEN
timeout 900 $AGEN_CMD < prompt.txt > out.log 2>&1; echo rc=$?
pytest -q tests/test_http_client.py | tail -1
# debug: hitung panggilan identik + baca galat mentah
jq -r '.tool,.args' audit.jsonl | sort | uniq -c | sort -rn | head -5
tail -40 run.log | cut -c1-200
# audit arsitektur: bandingkan jalur langsung vs wrapper (prompt sama, temperature 0)
curl -s $BASE/v1/chat/completions -H "Authorization: Bearer $K" -H 'Content-Type: application/json' \
  -d @payload.json | jq -r '.choices[0].message.content' | head -c 400
```

## Anggota
Anggota yang digabung, urut sesuai manifest: `hx-agent-eval`, `hx-agent-introspect`, `hx-agent-arch-audit`, `hx-agent-harness`, `hx-agent-introspection-debugging`, `hx-agentic-harness`.

## Anggota: hx-agent-eval
> Use when bandingkan agen koding head-to-head.

# Eval agen koding — head-to-head yang bisa diulang

Ditulis ulang dari `agent-eval` (ECC): alih-alih "rasanya Claude lebih bagus", ukur dengan tugas YAML,
git worktree terpisah, dan tiga metrik: lulus, biaya, waktu.

## When to Use
- Memilih antara dua+ agen koding / model / prompt harness.
- Cek regresi sesudah ganti model atau ganti tool.
- Membuktikan kepada bos mana yang lebih murah per tugas selesai.
- Bukan untuk: benchmark publik (MMLU dsb) atau uji satu prompt (pakai `hx-agent-harness`).

## Bentuk tugas (satu berkas YAML per tugas)
```yaml
name: add-retry-logic
repo: ./my-project
commit: abc1234          # kunci reproduksi
prompt: |
  Tambah retry exponential backoff, max 3, delay 1s→30s.
judge:
  - type: pytest
    command: pytest tests/test_http_client.py -v
  - type: grep
    pattern: "exponential_backoff|retry"
    files: src/http_client.py
```

## Alur
1. Kumpulkan 5–10 tugas dari bug/PR nyata repo sendiri — jangan tugas karangan.
2. Untuk tiap agen × tugas: `git worktree add`, jalankan agen, jalankan judge, rekam.
3. Ulang 3× (`--runs 3`) untuk mengukur konsistensi (3/3 vs 1/3).
4. Laporan: lulus%, biaya per tugas, detik per tugas, konsistensi, modal (pass@1, pass@3).

## Perintah kunci
```bash
git worktree add -f /tmp/wt-$AGEN $COMMIT && cd /tmp/wt-$AGEN
timeout 900 $AGEN_CMD < prompt.txt > out.log 2>&1; echo rc=$?
pytest -q tests/test_http_client.py | tail -1
# bandingkan dua agen pada tugas yang sama, 3 kali
for i in 1 2 3; do ./run.sh $AGEN; done | sort | uniq -c
```

## Jebakan
- Commit tidak dipatok → tugas berubah di tengah eval, hasil tidak bisa dibandingkan.
- Judge hanya "kode ada" (grep) → lolos palsu; wajib ada judge perilaku (pytest/kurva).
- Satu putaran saja → agen beruntung dinilai lebih baik; minimal 3.

## Verifikasi
- Ulangi satu tugas yang gagal → hasil harus gagal lagi (deterministik) atau catat variansnya.
- Laporan memuat angka mentah per putaran, bukan hanya rata-rata.

## Anggota: hx-agent-introspect
> Use when agen gagal berulang: debug 4 fase.

# Debug introspektif agen — 4 fase sebelum eskalasi

Ditulis ulang dari `agent-introspection-debugging` (ECC): daftar periksa agar agen yang macet
berhenti dan memeriksa dirinya, bukan menembak ulang tool yang sama.

## When to Use
- Agen gagal berulang, looping panggilan identik, atau membakar token tanpa kemajuan.
- Agen menyimpang dari tugas (menjawab hal lain) atau berhenti di tengah.
- Sebelum eskalasi ke manusia: setiap kegagalan harus punya catatan fase.
- Bukan untuk: bug logika di satu fungsi (pakai `systematic-debugging`).

## Empat fase (sedikitnya 1 bukti per fase)
1. **Capture** — simpan: permintaan terakhir, respons alat, galat mentah, hitungan panggilan, waktu.
2. **Diagnose** — klasifikasi akar: salah tool / argumen salah / observasi tak terbaca / loop retry / konteks penuh / tujuan kabur. Tulis satu baris hipotesis + cara menguji.
3. **Contain & recover** — hentikan loop: ganti parameter (bukan ulangi sama), kecilkan langkah, jatuh ke jalur lain, atau berhenti dengan laporan.
4. **Laporan** — `fakta` (keluaran nyata) · `hipotesis` (belum terbukti) · `perubahan` · `langkah berikutnya`.

## Aturan
- Satu hipotesis satu uji; jangan mengubah dua hal sekaligus.
- Kegagalan identik 3× berturut-turut = dilarang mengulang ke-4 dengan argumen sama.
- Catat di berkas (log/ledger), jangan hanya di konteks — konteks bisa hilang saat kompaksi.

## Perintah kunci
```bash
# bukti loop: hitung panggilan identik terakhir
jq -r '.tool,.args' audit.jsonl | sort | uniq -c | sort -rn | head -5
# cek galat mentah, bukan ringkasan agen
tail -40 run.log | cut -c1-200
```

## Jebakan
- "Coba lagi" tanpa diagnosis = fase 2 dilewati; loop kembali.
- Menyimpulkan dari ringkasan (bukan keluaran mentah) = akar salah.
- Laporan tanpa hipotesis menguji = tak bisa dipelajari putaran berikut.

## Verifikasi
- Jalur gagal diulang sesudah perbaikan → harus berhenti dengan sebab berbeda (atau sukses).
- Laporan memuat minimal satu keluaran mentah.

## Anggota: hx-agent-arch-audit
> Use when audit arsitektur agen LLM 12 lapis.

# Audit arsitektur agen — 12 lapis yang bisa merusak jawaban

Diproduksi ulang dari pola `agent-architecture-audit` (ECC), ditulis ulang untuk kerja lapangan:
temukan lapisan mana yang membusukkan jawaban SEBELUM menyalahkan model.

## When to Use
- Agen menjawab salah padahal model yang sama benar di playground/direct API.
- Ada satu lapisan pembungkus baru (prompt, memori, retry, format) lalu mutu turun.
- Sedang men-debug >15 menit tanpa akar masalah yang jelas.
- Bukan untuk: debug satu bug kode (pakai `systematic-debugging`) atau benchmark mutu (pakai `hx-agent-eval`).

## 12 lapis yang wajib diperiksa berurutan
| # | Lapis | Gejala khas |
|---|---|---|
| 1 | System prompt | instruksi saling bertabrakan / membengkak |
| 2 | Riwayat sesi | konteks basi dari turn lalu ikut terkirim |
| 3 | Memori panjang | topik lama menyeruak ke percakapan baru |
| 4 | Distilasi/kompaksi | ringkasan dikutip sebagai fakta baru |
| 5 | Active recall | ringkas ulang berulang, membakar konteks |
| 6 | Pemilihan tool | tool salah / dilewati padahal ada |
| 7 | Eksekusi tool | mengaku memanggil, padahal tidak |
| 8 | Tafsir output tool | membaca keluaran salah atau membuangnya |
| 9 | Pembentukan jawaban | format rusak di output akhir |
| 10 | Render transport | UI/API/CLI memutasi jawaban valid |
| 11 | Loop perbaikan tersembunyi | retry/fallback diam-diam = LLM kedua |
| 12 | Persistensi/cache | state kedaluwarsa dipakai sebagai bukti |

## Alur audit
1. Bekukan satu kasus gagal: simpan payload lengkap, respons, dan stampel waktu.
2. Jalankan kontrol **direct API** dengan prompt yang sama, tanpa lapisan → tentukan model vs wrapper.
3. Periksa lapis 1→12 satu per satu; catat hanya yang punya bukti (setiap temuan = berkas+baris atau cuplikan).
4. Untuk tiap temuan tulis satu baris dampak: `[lapis] mekanisme → akibat`.
5. Uji ulang kasus yang sama sesudah tiap perbaikan tunggal (satu perubahan = satu bukti).

## Perintah kunci
```bash
# bandingkan jalur langsung vs lewat wrapper (prompt sama, temperature 0)
curl -s $BASE/v1/chat/completions -H "Authorization: Bearer $K" -H 'Content-Type: application/json' \
  -d @payload.json | jq -r '.choices[0].message.content' | head -c 400
# cari lapis retry tersembunyi di kode agen
grep -rnE 'retry|fallback|except.*:.*continue' --include='*.py' | head
```

## Jebakan
- Menyalahkan model padahal prompt ganda (aturan lama + skill) → lapis 1 lebih dulu.
- Kompaksi yang menyimpan angka tanpa tanggal = lapis 4+12 (paling sering jadi "halusinasi").
- Retry yang membentuk permintaan baru (bukan identik) diam-diam menghasilkan jawaban yang tak pernah dilacak.

## Verifikasi
- Kasus yang sama gagal tanpa perbaikan, lulus sesudah satu perubahan, dan direct API tetap sama.
- Setiap temuan punya path+baris atau cuplikan keluaran; yang tanpa itu ditulis kandidat.

## Anggota: hx-agent-harness
> Use when rancang action space dan observasi agen.

# Harness agen — action space, observasi, pemulihan

Ditulis ulang dari `agent-harness-construction` (ECC) plus syarat operasional Hermes.
Mutu output dibatasi empat hal: action space, observasi, pemulihan, anggaran konteks.

## When to Use
- Merancang tool/MCP baru atau merombak tool yang sering disalahgunakan agen.
- Agen selesai sebagian, looping, atau mengaku selesai tanpa bukti.
- Menambah skill baru dan ingin memastikan ia dipanggil dengan benar.
- Bukan untuk: memperbaiki satu tool rusak (pakai `systematic-debugging`).

## Aturan action space
1. Nama tool stabil, kata kerja eksplisit (`baca_berkas`, `cari_pola`), bukan `tool1`.
2. Skema input dulu, sisanya opsional; validasi di dalam tool, bukan diserahkan ke prompt.
3. Bentuk output deterministik (kunci sama, tipe sama).
4. Hindari catch-all tool (`run_anything`) kecuali tak terpisahkan.

## Granularitas
- Risiko tinggi (deploy, migrasi, izin) → tool mikro, wajib konfirmasi argumen.
- Edit/baca/cari umum → sedang.
- Makro hanya bila round-trip lebih mahal dari isi.

## Kontrak observasi (setiap respons tool)
`status` · `summary` (satu baris) · `next_actions` · `artifacts` (path/id).

## Kontrak pemulihan (setiap jalur galat)
`cause` (petunjuk akar) · `retry_safe` (ya/tidak + argumen) · `stop_condition`.

## Anggaran konteks
- System prompt minimal & tidak berubah.
- Panduan besar → skill yang dimuat saat perlu.
- Pangkas di batas fase, bukan pada angka token acak; kompaksi = ringkasan berlabel waktu.

## Pola arsitektur
ReAct untuk eksplorasi · function calling untuk alur tetap · hybrid (rencana ReAct + eksekusi typed tool) paling tahan.

## Perintah kunci
```bash
# ukur dampak perubahan harness sebelum-sesudah pada 10 tugas tetap
python3 eval_10.py --sebelum > a.json; python3 eval_10.py --sesudah > b.json
jq -n '{lulus_a:(input|.lulus), lulus_b:(input|.lulus)}' a.json b.json
```

## Jebakan
- Terlalu banyak tool serupa → agen bingung memilih (gabung atau hapus).
- Error tanpa `next_actions` → agen mengulang panggilan yang sama.
- Menambah skill/router baru tanpa menguji pemanggilannya (ukur 10/10 tembak).

## Verifikasi
- Uji satu tugas sukses dan satu tugas gagal: keduanya harus memberi status berbeda + next_actions.
- Completion rate naik atau tetap, retry per tugas turun.

## Anggota: hx-agent-introspection-debugging
> Use when hx agent introspection debugging.

# agent-introspection-debugging

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/agent-introspection-debugging/SKILL.md` (sumber asli).

# Agent Introspection Debugging

Use this skill when an agent run is failing repeatedly, consuming tokens without progress, looping on the same tools, or drifting away from the intended task.

This is a workflow skill, not a hidden runtime. It teaches the agent to debug itself systematically before escalating to a human.

## When to Activate

- Maximum tool call / loop-limit failures
- Repeated retries with no forward progress
- Context growth or prompt drift that starts degrading output quality
- File-system or environment state mismatch between expectation and reality
- Tool failures that are likely recoverable with diagnosis and a smaller corrective action

## Scope Boundaries

Activate this skill for:
- capturing failure state before retrying blindly
- diagnosing common agent-specific failure patterns
- applying contained recovery actions
- producing a structured human-readable debug report

Do not use this skill as the primary source for:
- feature verification after code changes; use `verification-loop`
- framework-specific debugging when a narrower ECC skill already exists
- runtime promises the current harness cannot enforce automatically

## Four-Phase Loop

### Phase 1: Failure Capture

Before trying to recover, record the failure precisely.

Capture:
- error type, message, and stack trace when available
- last meaningful tool call sequence
- what the agent was trying to do
- current context pressure: repeated prompts, oversized pasted logs, duplicated plans, or runaway notes
- current environment assumptions: cwd, branch, relevant service state, expected files

Minimum capture template:

```markdown
## Failure Capture
- Session / task:
- Goal in progress:
- Error:
- Last successful step:
- Last failed tool / command:
- Repeated pattern seen:
- Environment assumptions to verify:
```

### Phase 2: Root-Cause Diagnosis

Match the failure to a known pattern before changing anything.

| Pattern | Likely Cause | Check |
| --- | --- | --- |
| Maximum tool calls / repeated same command | loop or no-exit observer path | inspect the last N tool calls for repetition |
| Context overflow / degraded reasoning | unbounded notes, repeated plans, oversized logs | inspect recent context for duplication and low-signal bulk |
| `ECONNREFUSED` / timeout | service unavailable or wrong port | verify service health, URL, and port assumptions |
| `429` / quota exhaustion | retry storm or missing backoff | count repeated calls and inspect retry spacing |
| file missing after write / stale diff | race, wrong cwd, or branch drift | re-check path, cwd, git status, and actual file existence |
| tests still failing after “fix” | wrong hypothesis | isolate the exact failing test and re-derive the bug |

Diagnosis questions:
- is this a logic failure, state failure, environment failure, or policy failure?
- did the agent lose the real objective and start optimizing the wrong subtask?
- is the failure deterministic or transient?
- what is the smallest reversible action that would validate the diagnosis?

### Phase 3: Contained Recovery

Recover with the smallest action that changes the diagnosis surface.

Safe recovery actions:
- stop repeated retries and restate the hypothesis
- trim low-signal context and keep only the active goal, blockers, and evidence
- re-check the actual filesystem / branch / process state
- narrow the task to one failing command, one file, or one test
- switch from speculative reasoning to direct observation
- escalate to a human when the failure is high-risk or externally blocked

Do not claim unsupported auto-healing actions like “reset agent state” or “update harness config” unless you are actually doing them through real tools in the current environment.

Contained recovery checklist:

```markdown
## Recovery Action
- Diagnosis chosen:
- Smallest action taken:
- Why this is safe:
- What evidence would prove the fix worked:
```

### Phase 4: Introspection Report

End with a report that makes the recovery legible to the next agent or human.

```markdown
## Agent Self-Debug Report
- Session / task:
- Failure:
- Root cause:
- Recovery action:
- Result: success | partial | blocked
- Token / time burn risk:
- Follow-up needed:
- Preventive change to encode later:
```

## Recovery Heuristics

Prefer these interventions i

## When to Use

- Maximum tool call / loop-limit failures
- Repeated retries with no forward progress
- Context growth or prompt drift that starts degrading output quality
- File-system or environment state mismatch between expectation and reality
- Tool failures that are likely recoverable with diagnosis and a smaller corrective action

- Bukan untuk: tugas di luar cakupan agent-introspection-debugging; pakai skill domain lebih tepat.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `affaan-m/ECC` — `.agents/skills/agent-introspection-debugging/SKILL.md`

## Anggota: hx-agentic-harness
> Use when build or audit an agentic harness.

# Harness agentic — loop, alat, memori, konteks, keselamatan

Ditulis ulang dari `agents-best-practices` (DenisSergeevitch) + `agent-harness-construction` (ECC),
dipadatkan jadi prosedur yang bisa dipakai membangun/mengaudit harness Hermes atau lainnya.

## When to Use
- Merancang agen baru (MVP blueprint) atau mengaudit harness yang sudah jalan.
- Agen loop terus, lupa tugas, atau makin mahal tanpa hasil.
- Bukan untuk: satu bug kode (pakai `systematic-debugging`) atau eval head-to-head (pakai `hx-agent-eval`).

## Enam bagian yang menentukan
1. **Loop** — rencana → aksi → observasi → keputusan. Batas: iterasi maks, batas waktu, kriteria berhenti.
2. **Alat** — action space kecil & tegas; skema input dulu; keluaran `{ok, data|error, next}`; tanpa catch-all.
3. **Konteks** — system prompt stabil & pendek; loading panduan on-demand (skill); kompaksi di batas fase.
4. **Memori** — terpisah dari konteks: fakta tahan lama (memori), prosedur (skill), riwayat (transkrip).
5. **Keamanan** — izin per alat (baca/tulis/eksekusi), rahasia via berkas 0600, batas dampak (bak
   sebelum ubah, jangan hapus tanpa arsip).
6. **Observasi & eval** — setiap panggilan alat dicatat; ukuran: selesai%, retry/tugas, biaya, waktu.

## Prosedur MVP (2 jam)
1. Tulis satu kalimat tujuan + kriteria sukses yang bisa diperiksa (angka/berkas).
2. Rancang 3-5 alat minimum; tulis docstring/skema dan kontrak keluaran.
3. Rangkai loop dengan batas iterasi; tiap iterasi simpan jejak (log JSONL).
4. Tambah kriteria berhenti: sukses / gagal setelah N / butuh manusia.
5. Ukur pada 5 tugas nyata; catat angka sebelum-sesudah perubahan.

## Audit cepat (10 menit)
- Ada batas iterasi & waktu? (kalau tidak → biaya tak terkendali)
- Tiap alat punya kontrak keluaran + error yang bisa ditindak?
- Ada alat destruktif tanpa pagar (bak/konfirmasi)?
- Rahasia muncul di prompt/argumen/keluaran?
- Konteks memuat seluruh dokumen padahal bisa on-demand?
- Ada catatan hasil (log) untuk tiap panggilan?

## Jebakan lapangan
- Alat serupa berlebihan → agent bolak-balik memilih (gabungkan).
- Prompt ganda (SOUL + AGENTS + skill) saling bertentangan → hambatan utama.
- Retry yang membentuk permintaan baru (bukan identik) → jawaban tak terlacak.
- Kompaksi yang kehilangan tanggal → ringkasan dikira fakta baru.

## Verifikasi
- Dua tugas: satu sukses (berhenti sendiri), satu gagal (berhenti dengan laporan + next).
- Jejak log memuat argumen, hasil, waktu, biaya.

## Jebakan
- Commit tidak dipatok atau satu putaran saja → hasil tidak bisa dibandingkan; minimal 3 putaran.
- Judge hanya grep 'kode ada' → lolos palsu; wajib judge perilaku (pytest/kurva).
- Menyalahkan model padahal prompt ganda (aturan lama + skill) → periksa lapis 1 lebih dulu.
- Kompaksi yang menyimpan angka tanpa tanggal = sumber 'halusinasi' paling sering (lapis 4+12).
- Laporan tanpa hipotesis yang diuji tidak bisa dipelajari putaran berikutnya.

## Sumber
- https://www.anthropic.com/engineering/building-effective-agents — pola workflow vs agent dan kapan memakai tool sederhana.
- https://www.anthropic.com/engineering/multi-agent-research-system — arsitektur orkestrator/pekerja dan batas konteks.
- https://arxiv.org/abs/2210.03629 — ReAct: loop rencana-aksi-observasi yang jadi dasar harness.
- https://modelcontextprotocol.io — antarmuka tool standar yang membatasi action space agen.
