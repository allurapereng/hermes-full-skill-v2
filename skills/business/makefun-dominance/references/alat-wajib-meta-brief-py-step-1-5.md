## Alat wajib: `meta_brief.py` (STEP 1–5)

```
python3 /root/makefun/meta_brief.py <RULES.txt | slug>
```
Menghasilkan `requirement_matrix` (eksplisit · dinilai · larangan), `hidden_checklist`, dan
`strategy_hint` dari **berkas nyata** — termasuk median judul & ukuran dossier pemenang kategori itu.
Uji nyata: x-reposts → kategori Growth, 848 entri juara, median judul **30 char**, dossier **220 KB**;
token-radar → Trading, median judul 30 char.

Dua pitfall alat ini: **kategori dibaca dari `competition.yaml`**, bukan dari memindai kata di RULES (kata
"trading" yang muncul sepintas pernah membuat bounty sosial diklasifikasi Trading dan membandingkannya dengan
korpus yang salah); dan **median yang tidak ada harus ditulis "tidak tercatat"**, bukan 0 — 0 terbaca sebagai
"pemenang kami nol byte" dan menyesatkan keputusan berikutnya.

