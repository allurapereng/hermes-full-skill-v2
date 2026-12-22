---
name: marketing-psychology
description: "Use when turning psychology models into page tests."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Marketing psychology

Kerangka kerja untuk memilih model psikologi persuasi yang menjawab satu perilaku
pengguna, lalu menerjemahkannya menjadi perubahan halaman yang bisa diuji.

## When to Use

- Use when a page, email, pricing table or onboarding step must change one
  specific user behavior (click CTA, upgrade, finish signup).
- Use when the funnel has a named drop-off and you must explain which belief,
  friction, or competing option causes it.
- Use when you need 3-5 scored, testable changes rather than a list of buzzwords.
- Bukan untuk: copywriting tone/voice atau headline massal (pakai `brand-voice`,
  `article-writing`), SEO keyword research, media buying, atau desain visual
  (pakai `ui-ux-pro-max`). Bukan juga untuk membenarkan scarcity palsu atau
  dark pattern; guardrail etika di bawah tetap bagian dari skill ini.

## Alur kerja

1. **Define the behavior** — satu kalimat, kata kerja terukur: "pengguna memilih
   paket Pro dalam 60 detik setelah melihat pricing". Jawab: apa perilaku persisnya?
   Di mana pengguna ragu atau berhenti? Keyakinan apa yang harus berubah? Berapa
   biaya salah? Sudah pernah diuji?
2. **Peta journey** — awareness → consideration → decision → retention. Tandai
   titik keputusan dan blocker (harga, bukti, kepercayaan, usaha).
3. **Shortlist 5-8 model** dari daftar: default effect, social proof, loss aversion,
   anchoring, scarcity, reciprocity, commitment & consistency, authority,
   cognitive load/friction, curiosity gap, goal gradient/endowed progress,
   variable reward, IKEA effect, paradox of choice.
4. **Buang model yang tidak memetakan langsung** ke perilaku dan journey step.
5. **Skor dengan PLFS**; hanya model lolos ambang masuk rekomendasi.
6. **Rekomendasikan 3-5 model teratas** dengan format: *why it works* (mekanisme) →
   *where to apply* (elemen/step) → *what to test* (varian A/B, metrik utama) →
   *ethical guardrail* (klaim benar, bisa dibuktikan, pengguna tetap bisa memilih).
7. **Rancang tes**: satu model per varian, metrik utama + metrik penjaga
   (refund, komplain, unsubscribe), durasi dan ukuran sampel.

## Daftar model dan mekanisme singkat

| Model | Mekanisme | Contoh perubahan |
|---|---|---|
| Default effect | Opsi bawaan dipilih mayoritas | Paket tahunan jadi default |
| Social proof | Ikut perilaku mayoritas | "12.400 tim memakai fitur ini" |
| Loss aversion | Kerugian lebih terasa dari untung | "Draft hilang setelah 7 hari" |
| Anchoring | Angka pertama jadi acuan | Harga tahunan tampil sebelum bulanan |
| Scarcity | Kelangkaan menaikkan nilai | Slot batch nyata, bukan timer palsu |
| Reciprocity | Diberi dulu baru diminta | Template gratis sebelum signup |
| Commitment & consistency | Langkah kecil mengikat | Onboarding 2 pertanyaan dulu |
| Cognitive load | Kurangi pilihan/usaha | 3 tier, opsi lanjutan dilipat |
| Goal gradient | Progres mendorong penyelesaian | Progress bar onboarding |

## Skor PLFS (Psychological Leverage & Feasibility Score)

```
Implementation Cost = 6 - Implementation Ease        (Ease 1..5)
PLFS = min(15, (Leverage + Fit + Speed + Ethics) - Implementation Cost)
```

Semua komponen 1-5. `Leverage` = kekuatan model untuk perilaku ini, `Fit` = kecocokan
journey, `Speed` = cepatnya efek terlihat, `Ethics` = bisa dijalankan dengan klaim
jujur. Contoh: `min(15, (5+5+4+5) - (6-4)) = min(15, 17) = 15`.

```python
# name, leverage, fit, speed, ethics, ease (1..5)
models = [
    ("default effect", 5, 5, 4, 5, 4),
    ("anchoring",      4, 5, 5, 4, 5),
    ("scarcity",       4, 4, 5, 2, 5),
]
for name, lev, fit, spd, eth, ease in models:
    cost = 6 - ease
    print(f"{name:16s} cost={cost} PLFS={min(15, lev+fit+spd+eth-cost)}")
```

## Perintah nyata

```bash
# hitung satu baris untuk cek cepat
python3 -c 'print(min(15, (5+5+4+5) - (6-4)))'   # -> 15

# susun tabel skor dari CSV kandidat (name,leverage,fit,speed,ethics,ease)
python3 - <<'PY'
import csv
rows = list(csv.DictReader(open("kandidat.csv")))
for r in rows:
    n = [int(r[k]) for k in ("leverage", "fit", "speed", "ethics", "ease")]
    cost = 6 - n[4]
    print(f"{r['name']:20s} PLFS={min(15, sum(n[:4]) - cost)}")
PY
```

Untuk tier: tampilkan 3 paket, tandai "Recommended", lipat opsi lanjutan di balik
"Bandingkan semua fitur" agar pilihan utama tidak tenggelam.

## Jebakan

- **Lebih dari 5 model** membuat rekomendasi tidak bisa diuji; pilih 3-5.
- **PLFS ≤ 0** berarti model tidak layak untuk perilaku ini; jangan dipaksakan.
- **Menumpuk dua model di elemen sama** (scarcity + countdown) mengaburkan atribusi A/B.
- **Scarcity/social proof palsu** merusak kepercayaan dan bisa melanggar aturan
  perlindungan konsumen; pakai angka yang bisa diverifikasi.
- **Mengukur klik saja** tanpa metrik penjaga menghasilkan optimasi jangka pendek.
- **Lupa baseline**: tanpa angka sebelum perubahan, "naik 20%" tidak terbukti.

## Verifikasi

- Hitung ulang tabel PLFS dua kali; keluaran identik dan model PLFS ≤ 0 tidak muncul.
- Setiap rekomendasi punya model, mekanisme, lokasi, varian tes, metrik utama,
  metrik penjaga, guardrail etika.
- Uji dengan satu kandidat sengaja salah (PLFS negatif); pastikan tersaring.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://cialdini.com/principles — tujuh prinsip persuasi Cialdini.
- https://nngroup.com/articles/psychology-study-guide — peta prinsip psikologi untuk UX.
- https://nngroup.com/articles/scarcity-principle-ux — kapan scarcity legit dan kapan merusak.
- https://cxl.com/blog/cialdinis-principles-persuasion — contoh penerapan per prinsip.
