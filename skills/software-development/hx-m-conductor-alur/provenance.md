# Provenance — merge 4 skill `conductor-*` → `hx-m-conductor-alur`

- Klaster: 4 skill `software-development/conductor-*` (satu per fase: new-track, implement, revert,
  validator). Domain sama: alur track Conductor di repo ber-`conductor/`. Tidak dicampur dengan
  klaster `agentic-skills-*` (domain biner/RE/riset/UI).
- Sumber upstream: paket internal "impor" (`vendor: impor`, `license: MIT`), SKILL.md + `references/asli.md`
  verbatim dari upstream.
- Arsip (dipindah **sebelum** router ditulis, supaya router tidak kalah di pengujian pilih):
  `skills-arsip/merge-conductor-20261220-000904/20261220-000904/` — manifest
  `manifest-20261220-000904.json` memuat perintah `pulih` per sumber.
- Backup penuh sebelum merge: `backup/skills-sebelum-merge-klaster-20261220-000904.tgz`.

Tipe merge: **M3** (langkah saling melengkapi) — keempat sumber adalah fase berurutan dari satu
siklus, bukan duplikat. Yang ditingkatkan saat digabung:

- Satu tabel fase (masuk → keluaran) menggantikan empat menu pilihan terpisah yang tidak saling tahu.
- Kontrak format `conductor/` (berkas, penanda `[ ]`/`[~]`/`[x]`) dipaku sekali di router; tiap fase
  memakainya, jadi penanda antar-fase tidak lagi ditafsirkan berbeda.
- `revert` diikat ke `git revert` per unit + `--grep` id track, dan validator dibuat baca-saja
  (sumber validator sudah baca-saja, tapi tidak menyebut larangan memperbaiki tanpa diminta).
- Jebakan lintas fase ditambahkan dari bukti eksekusi: `git revert` atas commit yang membuat track
  ikut menghapus `spec.md`/`plan.md` (tidak ada di sumber mana pun).

Yang tidak diubah: struktur `conductor/` upstream, penanda status, dan urutan satu-pertanyaan-per-giliran.
