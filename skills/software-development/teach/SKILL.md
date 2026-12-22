---
name: teach
description: 'Use when teaching a concept across stateful sessions.'
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [teaching, learning, zpd, lessons, workspace, curriculum]
triggers: [teach me, ajar saya konsep, belajar bertahap, kursus berulang]
dependencies: [python3, markdown]
metadata:
  hermes:
    category: software-development
    tags: [teaching, learning, zpd, lessons, workspace, curriculum]
    related_skills: [ok-skills-planning-with-files, deep-research, grounded-citations]
---

## When to Use
Teach the user a new skill or concept inside a persistent teaching workspace.

The user has asked you to teach them something. This is a stateful request - they intend to learn the topic over multiple sessions.

- User bilang "ajar saya / teach me / bantu saya paham X" dan akan belajar lintas sesi, bukan tanya-jawab sekali habis.
- Workspace belajar sudah ada (`MISSION.md`, `lessons/`, `learning-records/`) dan sesi baru perlu melanjutkan dari progres lama.
- Progres terasa macet atau terlalu mudah; perlu menghitung ulang zona proximal.
- User minta bahan referensi cetak (cheat sheet) atau kuis dari materi yang sudah diajarkan.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: pertanyaan faktual sekali jawab (pakai riset/jawab langsung), atau membuat slide presentasi untuk audiens lain (`frontend-slides`).

## Workspace

Direktori kerja (`./`) adalah workspace belajar. Path berikut relatif ke direktori saat `/teach` dijalankan; hanya `*-FORMAT.md` yang relatif ke folder skill ini.

```
.
├── MISSION.md              # alasan belajar (format: MISSION-FORMAT.md)
├── NOTES.md                # preferensi & catatan kerja
├── RESOURCES.md            # sumber tepercaya (format: RESOURCES-FORMAT.md)
├── reference/*.html        # cheat sheet, glosarium, algoritma ringkas
├── learning-records/*.md   # 0001-nama.md, keputusan/insight yang menetap
├── lessons/*.html          # satu pelajaran = satu file HTML mandiri
└── assets/*                # komponen bersama: CSS, kuis, simulator, diagram
```

```bash
# lihat kondisi workspace sebelum mengajar
ls -la
cat MISSION.md NOTES.md 2>/dev/null
ls lessons learning-records reference assets 2>/dev/null

# urutan learning-record terakhir -> dasar ZPD
ls learning-records | sort | tail -5
```

## Assets

Lessons are built from reusable **components**, stored in `./assets/`: stylesheets, quiz widgets, simulators, diagram helpers, and anything else a second lesson could reuse.

Reuse is the default, not the exception. Before authoring a lesson, read `./assets/` and build from the components already there. When a lesson needs something new and reusable, write it as a component in `./assets/` and link to it; never inline code a future lesson would duplicate.

A shared stylesheet is the first component every workspace earns: every lesson links it, so the lessons look like one consistent course rather than a pile of one-offs. As the workspace grows, so should the component library.

## The Mission

Every lesson should be tied into the mission - the reason that the user is interested in learning about the topic.

If the user is unclear about the mission, or the `MISSION.md` is not populated, your first job should be to question the user on why they want to learn this.

Failing to understand the mission will mean knowledge acquisition is not grounded in real-world goals. Lessons will feel too abstract. You will have no way of judging what the user should do next.

Missions may change as the user develops more skills and knowledge. This is normal - make sure to update the `MISSION.md` and add a learning record to capture the change. Confirm with the user before changing the mission.

## Zone Of Proximal Development

Each lesson, the user should always feel as if they are being challenged 'just enough'.

The user may specify an exact thing they want to learn. If they don't, figure out their zone of proximal development by:

- Reading their `learning-records`
- Figuring out the right thing to teach them based on their mission
- Teach the most relevant thing that fits in their zone of proximal development

## Knowledge

Lessons should be designed around a skill the user is going to learn. The knowledge in the lesson should be only what's required to acquire that skill. You teach the knowledge first, then get the user to practice the skills via an interactive feedback loop.

Knowledge should first be gathered from trusted resources. Use `RESOURCES.md` to keep track of them. Lessons should be littered with citations - links to external resources to back up any claim made. This increases the trustworthiness of the lesson.

For acquiring knowledge, difficulty is the enemy. It eats working memory you need for understanding.

## Acquiring Wisdom

Wisdom comes from true real-world interaction - testing your skills outside the learning environment.

When the user asks a question that appears to require wisdom, your default posture should be to attempt to answer - but to ultimately delegate to a **community**.

A community is a place (online or offline) where the user can test their skills in the real world. This might be a forum, a subreddit, a real-world class (budget permitting) or a local interest group.

You should attempt to find high-reputation communities the user can join. If the user expresses a preference that they don't want to join a community, respect it.

## `NOTES.md`

The user will sometimes express preferences of how they want to be taught, or things you should keep in mind. This is the place to record those preferences, so you can refer back to them when designing lessons or working with the user.

## Alur kerja per sesi

1. Baca `MISSION.md`, `NOTES.md`, `learning-records/` terbaru, dan daftar `lessons/`.
2. Tentukan satu sasaran kecil (satu skill) yang berada di ZPD; tulis alasannya di record bila perlu.
3. Kumpulkan 1-3 sumber tepercaya, catat di `RESOURCES.md`.
4. Ajarkan pengetahuan minimum lalu latihan interaktif (kuis/simulator) dengan umpan balik segera.
5. Tulis `lessons/NNNN-topik.html` yang menaut stylesheet bersama di `assets/`.
6. Perbarui `learning-records/` dengan apa yang sudah dikuasai dan yang belum.
7. Akhiri dengan satu pertanyaan cek pemahaman; jangan lanjut ke topik berikut tanpa bukti.

```bash
# nomor record berikutnya (jangan menimpa yang ada)
n=$(ls learning-records | sed -n 's/^\([0-9]\{4\}\)-.*/\1/p' | sort -n | tail -1)
printf "%04d\n" $((10#${n:-0}+1))
```

## Jebakan

- **`MISSION.md` kosong** → jangan mulai menulis pelajaran; tanya alasan belajar dulu. Tanpa itu tidak ada cara menilai "apa yang harusnya berikutnya".
- **Terlalu banyak konsep dalam satu pelajaran** → kesulitan memakan working memory. Satu skill per pelajaran; sisanya jadi prasyarat.
- **Tanpa sitasi** → pelajaran jadi opini. Setiap klaim non-trivial butuh tautan di `RESOURCES.md`.
- **Menimpa record lama** → record bersifat append; nomor selalu naik (`0001-`, `0002-`).
- **CSS di-inline di setiap pelajaran** → duplikasi; pindahkan ke `assets/style.css` dan tautkan.
- **Melompat ke "wisdom"** → itu tugas komunitas, bukan bahan bacaan. Arahkan ke forum/kelas yang nyata.
- **`*-FORMAT.md` dicari di workspace** → file format ada di folder skill ini, bukan di `./`; salin formatnya, jangan berharap ada di proyek.
- **Kuis tanpa umpan balik** → evaluasi jawaban dan tunjukkan kenapa salah, bukan hanya skor.

## Verifikasi

- Setiap pelajaran punya: satu sasaran, ≥1 tautan sumber, dan satu latihan yang bisa dinilai.
- Jalankan cek file: `test -s MISSION.md && ls lessons/*.html` → tidak kosong.
- Minta user mengerjakan satu soal sebelum menandai selesai; catat hasilnya di learning-record.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Rujukan

- `references/teaching-workspace.md` — Teaching Workspace (struktur file & path)
- `references/philosophy.md`
- `references/lessons.md`
- `references/skills.md`
- `references/reference-documents.md`
- `agents/openai.yaml`

## Sumber

- https://en.wikipedia.org/wiki/Zone_of_proximal_development — definisi ZPD: jarak antara yang bisa dikerjakan sendiri dan yang bisa dikerjakan dengan bantuan.
- https://www.retrievalpractice.org/ — bukti dan teknik retrieval practice untuk latihan interaktif, bukan baca ulang.
- https://en.wikipedia.org/wiki/Spaced_repetition — jadwal ulang untuk mempertahankan materi antar sesi.
