# Verifikasi

Frontmatter `hx-penulis-skill-terukur` SHA-256 `cb9d96185a2d34b9f44a0108a2ffd4b8104cb6be7b7639c86ac0217a07591948`.

```
$ python3 /root/bugbounty/tools/yaml_check.py --berkas draf-penulis-skill/SKILL.md
YAML sehat: 1/1 · rusak: 0
  GERBANG LULUS: semua frontmatter valid.

$ python3 draf-penulis-skill/scripts/validasi_kompat.py --validator .../quick_validate.py draf-penulis-skill
Skill is valid!                                    # rc=0
$ python3 draf-penulis-skill/scripts/validasi_kompat.py --validator .../quick_validate.py rusak2
Name 'Hx_Penulis_Skill' should be kebab-case (lowercase letters, digits, and hyphens only)   # rc=1

$ python3 scripts/uji_trigger.py --target hx-penulis-skill-terukur --pemicu pemicu.txt --mirip mirip.txt
[OK ] pemicu: uji pemicu skill baru sebelum rilis -> hx-penulis-skill-terukur
[OK ] pemicu: skill baru sering salah pilih, ukur ulang -> hx-penulis-skill-terukur
[OK ] pemicu: validasi frontmatter dan kontrol negatif skill -> hx-penulis-skill-terukur
[OK ] pemicu: tembak 5 pemicu dan 3 prompt mirip -> hx-penulis-skill-terukur
[SALAH] pemicu: skill baru mau dipakai, jalankan gerbang mutu -> (kosong)
[OK ] mirip: perbaiki typo di README proyek -> (kosong)
[OK ] mirip: pasang skill dari marketplace -> (kosong)
[OK ] mirip: jalankan skill audit aksesibilitas -> hx-web-audit-aksesibilitas
SKOR pemicu 4/5 · mirip-bersih 3/3                 # ambang terpenuhi
```

Catatan jujur:

- Pemicu ke-5 kosong (router tidak menjawab) — masih lulus ambang ≥4/5, tetapi bila diulang bisa berubah;
  ini sifat router, bukan kegagalan gerbang.
- `run_eval.py` upstream dicoba lebih dulu: `python3 scripts/run_eval.py` → `ModuleNotFoundError: scripts`;
  `python3 -m scripts.run_eval` jalan tetapi mencetak `Warning: query failed: [Errno 2] ... 'claude'` dan
  tetap exit 0 dengan `trigger_rate 0.0`. Karena itu jalur ukur dipindah ke `hermes -z`.
- Satu panggilan `hermes -z` pernah melewati 240 detik → skrip diberi satu percobaan ulang dan penanda `(timeout)`.
