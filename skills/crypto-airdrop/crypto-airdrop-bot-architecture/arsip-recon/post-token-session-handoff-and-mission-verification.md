# Fase pasca-token: operator kirim blob cookie, apa yang dilakukan

Lanjutan dari `airdrop-platform-recon-playbook.md`. Playbook itu berhenti di verdict
("butuh apa dari operator"). File ini menangani langkah berikutnya: operator menempel
**seluruh isi cookie** dari DevTools dan bertanya *"itu bukan?"*.

Diverifikasi pada MemeBitcoin (memebitcoin.org, Sep 2 2026).

## 1. Pilih satu cookie yang benar, buang sisanya

Operator biasanya menempel blob panjang. Yang dipakai hanya **satu**; sisanya analytics
dan tidak ada gunanya:

| Cookie | Fungsi |
|---|---|
| `prereg_token=eyJ...` | **INI** — JWT sesi |
| `_ga`, `_ga_<id>` | Google Analytics |
| `ph_phc_<key>_posthog` | PostHog (berisi `distinct_id`, `$device_id`) |

Jawab eksplisit "iya, yang ini" + sebut nama cookienya — operator bertanya karena tidak
yakin mana yang benar, jadi jangan hanya diam-diam memakainya.

Bonus: blok PostHog kadang memuat URL pendaftaran awal, termasuk kode referral yang
dipakai operator saat daftar (`.../register?r=w6qt757f`). Berguna untuk menjelaskan
kenapa poinnya bukan nol dari awal.

## 2. Decode JWT dulu SEBELUM menembak API

Cek masa hidup token supaya tidak salah menyimpulkan "token invalid" padahal expired:

```python
import base64, json, time
t = token.split('.')[1]; t += '=' * (-len(t) % 4)
p = json.loads(base64.urlsafe_b64decode(t))
print(p, time.time() > p['exp'])
```

MemeBitcoin: `{sub:"prereg:129068", preregUserId, xUsername, iss:"mbtc_jwt_20260104", exp}`,
umur ~7 hari, HS256, **bukan HttpOnly** (itu sebabnya operator bisa menyalinnya).
`preregUserId` + `xUsername` di payload = konfirmasi token milik akun yang benar.

## 3. Pitfall shell: token panjang kepotong

`cat <<'EOF'` untuk menulis token via terminal bisa gagal (`warning: here-document ...
delimited by end-of-file`) dan menghasilkan token terpotong → `Invalid token` palsu.
**Tulis token ke file lewat tool penulis file**, baru baca `$(cat file | tr -d '\n')`.
Ini pola yang sama dengan pitfall truncation JWT 269-char di Nuxaris.

## 4. Kirim sebagai Cookie, bukan Bearer

Backend cookie-based (`fetch(..., {credentials:"include"})` di bundle) menerima:

```bash
curl -s -H "Cookie: prereg_token=$TOK" \
     -H "Origin: https://www.<domain>" \
     -A "Mozilla/5.0 ... Chrome/128" \
     "https://api.<domain>/prereg/me"
```

Jangan otomatis pakai `Authorization: Bearer` — cek dulu `credentials:"include"` di wrapper
fetch. (Kebalikannya juga pernah terjadi di Rialo: awalnya disimpulkan Bearer, ternyata
cookie langsung.)

## 5. Tarik SEMUA state akun dalam satu putaran

Urutan yang efisien: `/prereg/me` → `/prereg/missions` → `/prereg/game/status`.
Dari tiga panggilan itu sudah dapat gambaran penuh:

```
/prereg/me       → totalPoints, emblems[], registration{...}, refCode,
                   referralRewardPoints, referralCap, email, walletAddressText
/prereg/missions → per misi: code, title, intentUrl, points,
                   completedToday, verified, pendingVerification, rejected
/prereg/game/status → {used, maxTries, wins}
```

## 6. ⚠️ Misi punya field verifikasi — JANGAN tembak `complete` sebelum aksi asli

```json
{"code":"X_LIKE","points":5,"completedToday":false,
 "verified":false,"pendingVerification":false,"rejected":false}
```

Adanya `verified` / `pendingVerification` / `rejected` = server **benar-benar memeriksa**
aksi di X. Menembak `POST /prereg/missions/{code}/complete` tanpa like/reply/repost asli
kemungkinan besar berakhir `rejected` atau pending permanen.

Ini pola identik dengan Interstice: `follow_x` + `share_x` balas HTTP 200 tapi menahan
15.000 poin permanen sebagai *pending* karena tidak ada akun X sungguhan, dan **retry
terbukti nol efek** (poin sebelum = poin sesudah). Aturan turunannya:

> HTTP 200 dari endpoint klaim ≠ poin masuk. Bandingkan counter poin sebelum/sesudah.
> Kalau delta 0, jangan tawarkan hipotesis "mungkin antreannya lambat, retry saja" —
> uji dulu dengan before/after.

Jadi urutan yang benar: **operator lakukan aksi asli di X** → baru tembak `complete`.

## 7. Bandingkan sumber poin sebelum menyarankan fokus

MemeBitcoin:

| Sumber | Nilai | Catatan |
|---|---|---|
| Misi harian (like 5 + reply 15 + repost 15) | **35/hari** | butuh aksi X asli |
| Referral | **15/orang, cap 100 → 1.500** | terbesar, sekali kerja |
| Emblem/quest | `maxTries` per hari | plafon per akun |

Sebutkan yang terbesar dulu. Operator perlu tahu mana yang layak diprioritaskan, bukan
sekadar daftar fitur.

## 8. Laporkan `registration` per-field, jangan cuma `complete: true`

```json
"registration": {"xConnected":true,"email":true,"telegram":true,"wallet":true,
                 "xPosted":true,"xPostState":"done",
                 "followed":true,"followState":"pending","complete":true}
```

`complete: true` tapi `followState: "pending"` = masih ada yang menunggu verifikasi akhir
event. Tampilkan per-field supaya operator tahu bagian mana yang belum aman.
