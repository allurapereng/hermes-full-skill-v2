# Gate patterns

Klasifikasikan sebelum bicara bypass. Gate yang tidak bisa kamu namai adalah gate yang tidak bisa kamu jelaskan.

## Uji klasifikasi

Tanya: apakah limit ini tetap ada setelah menghapus `localStorage` + `sessionStorage` dan membuka jendela privat?

- Tetap -> **server-enforced**. Butuh akun baru, plan, atau provider lain.
- Hilang -> **client-enforced**. Reset counter atau buka kontrol yang disembunyikan.

## Sinyal

| Sinyal | Di mana | Kelas | Gerak |
|---|---|---|---|
| `402` | status respons | server | baca body untuk nama plan; redirect signup sering membawa `?plan=` |
| `429` + `Retry-After` | respons | server, berbasis waktu | back off, rotasi key, atau kurangi konkurensi |
| `403` dengan `upgrade`/`paywall` di body | respons | server | gate plan; client harus angkat error, bukan retry |
| `200` dengan `requires_plan: true` | body respons | server, soft | perlakukan sebagai gate, bukan sukses |
| `remaining` / `credits` / `quota` dijawab server | body respons | server | hanya provisioning yang menolong |
| counter di `localStorage["..."]` | storage | client | `localStorage.clear()`, atau hapus kuncinya |
| `isPro` / `isPaid` / `plan` dibaca dari storage | storage | client | nilai itu bisa dipalsukan di sisi client |
| modal dirender di atas konten, endpoint tetap 200 | DOM | client | panggil endpoint langsung, lewati modal-nya |
| tombol `disabled` / `hidden` | DOM | client | hapus atributnya; verifikasi endpoint-nya setuju |
| `trial` / `free_prompts` ditambah di JS | storage | client | reset, atau render ulang dengan nilai nol |

## Jalur termurah, berurutan

1. Anonim — pastikan dulu dengan probe tanpa auth.
2. Akun baru di endpoint signup resmi (perhatikan ToS program).
3. Reset sisi client (wipe storage) kalau limit-nya memang lokal — ini tidak melanggar apa pun karena tidak menyentuh server.
4. Kalau server sendiri mempercayai field yang dipasok client, laporkan itu sebagai temuan klasifikasi gate — jangan dipakai untuk menarik isi berbayar.
5. Kalau pembungkus menggating lebih keras daripada provider-nya, pakai API publik provider itu.

## Konfirmasi dengan

```bash
python3 ${HERMES_SKILL_DIR}/scripts/probe.py --url <endpoint>            # tanpa auth
python3 ${HERMES_SKILL_DIR}/scripts/probe.py --url <endpoint> --cookie "$C"
```

Exit code 2 berarti sebuah gate terklasifikasi. Jangan pernah melaporkan gate sebagai `[observed]` dari satu probe — konfirmasi dua kali, sekali terautentikasi.
