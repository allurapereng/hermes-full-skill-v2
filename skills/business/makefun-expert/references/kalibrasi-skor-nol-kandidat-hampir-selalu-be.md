## Kalibrasi skor: nol kandidat hampir selalu berarti skalanya salah

Skor berbobot (bayaran · peluang · kompetisi · skill · kompleksitas · waktu) hanya berguna kalau skalanya
dijangkar ke rentang hadiah nyata platform. Skala `10 + 18·log10(usd)` menaruh bounty $100 di **46** poin,
sehingga ambang 75 tidak pernah tercapai: pemindaian 198 bounty melaporkan "0 layak" padahal tiga kandidat
teratas ($100 dan $50, kolam 0) sebenarnya kuat.

- Jangkar yang dipakai: `100·log10(usd)/log10(1500)` → $5≈22 · $50≈61 · $100≈63 · $500≈85 · $1325≈98.
  Dengan ambang 75 hasilnya 4 kandidat layak — sesuai kenyataan pasar.
- **Uji skala pada kandidat yang sudah diketahui bagus** (bounty yang sedang kita kerjakan). Kalau ia gagal
  ambang, yang salah skala, bukan kandidatnya.
- Nama field API juga harus diverifikasi sebelum menyalahkan pasar: daftar bounty memakai `items` +
  `next_cursor` dengan `rewardAmount`/`submissionCount`, **bukan** `competitions`/`reward_usd`. Salah nama field
  = semua hadiah terbaca 0 dan semua peluang tampak sama rata.

