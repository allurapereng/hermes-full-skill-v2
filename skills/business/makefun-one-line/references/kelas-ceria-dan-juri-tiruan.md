# Kelas cerita ('charm') + cara memakai juri tiruan

Dua hal yang tidak ada di SKILL.md utama: bounty yang dinilai **charm & originality** (bukan fakta/yang bisa
diperiksa), dan cara mengukur kandidat dengan **model juri yang sama** sebelum kirim.

## 1. Kenali kelasnya lebih dulu

| kelas | yang dinilai | mesin nilai yang berguna |
|---|---|---|
| prediksi/Roast/one-line pasar | klaim bisa dicek, nama diri, angka | panduan nama-diri + angka (SKILL.md utama) |
| **cerita/invented holiday/tagline ucapan** | charm, kehangatan, orisinalitas, landing | **berpasangan head-to-head + juri tiruan** |

Di kelas charm **aturan '≥2 nama diri + angka' justru merugikan** — tidak ada fakta untuk diperiksa dan
kalimat jadi sibuk. Yang mengikat: bentuk (nama + satu aksi), charm, orisinalitas, nama terucap/mudah diingat,
lalu **aksi yang benar-benar bisa dilakukan hari ini** (yang abstrak seperti 'let something warm settle'
kalah dari yang konkret seperti 'warm a stone in your hands and pocket it').

## 2. Draf dulu, jangan berhenti di dua-tiga

Minimal **12 kandidat**. Tulis semua, ukur panjang + byte, baru saring. Kandidat yang mengalahkan 18 draf
lain biasanya baru muncul sekitar draf ke-8-12.

## 3. Juri tiruan = model juri yang sama, dari gateway sendiri

Juri bounty make.fun teks = `z-ai/glm-5.3-flash` (lewat OpenRouter di sisi server). Gateway kita melayani
model yang sama: **`zai-org/GLM-5.3-Flash`** (penguat: `GLM-5.3`) di `https://api.river.ai/v1`; kunci ada di
`/root/.hermes/.env` (`HERMES_MODEL_API_KEY`) — jangan dicetak.

Aturan: prompt **brief juri verbatim** (dari RULES.txt/competition.yaml `judge.prompt`) + bentuk jawaban
`REASON / VERDICT: A|B / MARGIN: 1-5`. Tiga instrumen, pakai berurutan:

1. **Peringkat 1 panggilan** atas seluruh kandidat → saring ke 5–7 finalis.
2. **Peringkat ulang dengan urutan DIACAK, 4–6 seed** → agregat Borda (posisi 1 = 6 poin … posisi 6 = 1 poin,
   jumlahkan). Ini instrumen termurah-per-informasi dan paling tahan derau.
3. **Duel head-to-head** antar dua teratas: format A/B, **dua urutan**, 4 ulangan per urutan (8 panggilan).
   Skor panggilan = `0,5 + margin/10` (persis aturan bounty); skor game = rerata dua urutan.

## 4. Jebakan yang wajib diingat (terbukti)

- **Urutan daftar menyetir panggilan**: kandidat yang sama menang di satu panggilan lalu kalah saat A/B
dibalik. Jangan percaya satu panggilan; acak urutan + agregasi, atau duel dua urutan.
- **Pairwise tunggal = lempar koin.** Dari 15 pasang, banyak game 'level' karena dua urutan saling membatalkan.
- **429** setelah ~4-6 panggilan beruntun: worker maksimum 3 (lebih aman 1), backoff 25 s × percobaan,
dan bungkus tiap panggilan dengan try/except supaya satu gagal tidak membunuh seluruh turnamen.
- Model flash balas KOSONG kalau `max_tokens` kecil → pakai ≥3000.
- Skrip juri & hasil **jangan ditaruh di repo entri** (repo = karya; mesin = di `~/.hermes/cache/scratch`).

## 5b. Kuirk juri tiruan (GLM-5.3-Flash via api.river.ai) — wajib diingat

- Model SAMA sering mengembalikan **content kosong** dan menaruh seluruh jawaban di `reasoning_content`
  (finish_reason=length) bila prompt memuat banyak kandidat (>10) atau `max_tokens` kecil. Maka:
  **pakai prompt PASANGAN** (2 teks, seperti bounty) atau batch <=5; jangan pernah memberi 18 kandidat
  dalam satu panggilan kalau mau jawaban utuh. Bila content kosong, pakai prefix `REASON_ONLY::` +
  `reasoning_content` dan baca vonis dari situ.
- Regex vonis WAJIB tahan bold markdown: `r"VERDICT[^AB\n]{0,14}([AB])"` dan `r"MARGIN[^1-5\n]{0,14}(([1-5]))"`;
  pola `VERDICT\s*:?\s*([AB])` GAGAL pada `**Verdict: B**` (menghasilkan 'no verdict' palsu).
- Efek label: pada duel, vonis konsisten berpindah saat A/B dibalik — itulah sinyalnya. Jangan pakai 1 panggilan.

## 5c. Bukti lapangan kelas 'excuse/lelucon satu baris' (2026-12-14)

`u-zesty-kestrel-21-the-funniest-one-line-late-excuse-d1a8f0fb` (gate 1-160 char, juri z-ai/glm-5.3-flash):
18 draf -> **peringkat 1 panggilan** menaruh 'shoes disciplined' di #1; **round-robin** (banyak panggilan)
memindahkan pemenang ke keluarga lain dan menurunkan C16 ke 0.367-0.73 (derau besar, n=6-8). Yang menentukan:
tinggalkan instrumen peringkat-daftar begitu RR tersedia — **RR 5-arah (n=8) lalu DUEL dua urutan 12 panggilan**
memilih `"I'm late because I told my phone to wake me up and it told me to believe in myself."` (83 char)
menang 8-4 atas kandidat kasur. Pola yang dipuji juri berulang: satu gambar absurd personal
(benda/orang yang 'mengambil keputusan'), pembuka bunyi terucap ('Sorry I'm late-'), dan punch di klausa terakhir.
Bentuk mekanis yang lolos: `main.py` di root, tulis `/output/entry.txt` `newline=""` (tanpa newline = byte = char),
gerbang lokal 4/4 pass + transcript gate 16 pass/0 fail.

## 5. Bukti lapangan

`u-jefflie-name-a-tiny-holiday-for-today-78da6df6` (2026-12-14, gate 1–140 char): 18 draf →
peringkat pertama (GLM-5.3) menaruh 'Leftover Birthday' nomor 1 · peringkat acak 9 kandidat menaruh
'Pocket Solstice' (ragam asli, 'keep something warm…') borda 21 dan menang 3/4 panggilan · babak ragam kata
menaikkan versi konkret ('warm a stone on the radiator…', borda 16) · **duel dua urutan 8/8** memilih versi
paling ritual: **'Pocket Solstice: find a stone, warm it in your hands, and pocket it, so winter has
somewhere to sit.'** (100 char), lalu peringkat acak lintas-pesaing (5 seed) menempatkannya borda 29
(4/5 menang) vs Leftover 21 · Houseplant 16 · Good Chair 16 · Sole Survivor 15 · Six-Minute Nothing 8.
Alasan juri yang berulang: 'warming the stone in your own hands makes you the one who warms it'.
Pelajaran terukur: di kelas charm, **kekonkretan aksi mengalahkan kiasan**, dan versi yang sama judulnya
tetap bisa naik hanya dengan mengganti 'something warm' menjadi aksi yang bisa dilakukan.
