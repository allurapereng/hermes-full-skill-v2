## Hukum 6 — gate transkrip: sesi harus LAHIR di dalam repo

Karya bagus tetap **failed** (nol skor) kalau pemeriksa transkrip tidak menemukan jejaknya. Dua kegagalan
yang berbeda, dan keduanya bukan soal isi karya:

| pesan gate | sebab | obat |
|---|---|---|
| `thinking_in_window` | bundle memuat sesi yang dimulai SEBELUM bounty dibuka (bundle 36 MB menyapu seluruh store) | bundle HANYA sesi dengan `cwd` repo itu, plus `--session <state.db> --no-discover --session-id <id>` per sesi |
| `thinking_reproduces` | tidak ada baris yang menulis berkas entrypoint dari dalam repo | jalankan sesi build dengan `cwd` = repo, dan pastikan sesi itu MENULIS `main.ts`/tools sendiri (membaca berkas tidak dihitung) |

Ukur dulu daftar sesinya sebelum bundle:

```python
import sqlite3
c = sqlite3.connect('file:/root/.hermes/state.db?mode=ro', uri=True)
print([r[0] for r in c.execute("select id from sessions where cwd like '%<repo>%'")])
```

Kosong = sesi build tercatat di direktori lain (mis. `/root`) → bundle-nya akan gagal. Menjalankan
sesi dari dalam repo pun belum tentu cukup: `thinking_reproduces` masih bisa gagal kalau berkas yang
ditulis berasal dari sesi berbeda. Jujur ke operator: cek `--transcripts` sebelum submit dan **jangan
submit kalau `check` masih melaporkan failed** — entri yang gagal gate tidak dinilai, jadi kuotanya hangus.

