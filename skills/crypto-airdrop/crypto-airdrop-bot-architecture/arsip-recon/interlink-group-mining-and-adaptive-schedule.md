# InterLink — Claim Flow Lengkap + Group Mining + Adaptive Scheduling

`src/claim.py` harus nge-klaim **3 hal**, bukan cuma airdrop frame. Bot yang cuma nembak
`claim-airdrop` bikin status di APK tetap "belum diclaim" walau prosesnya online:
1. Mining 4 jam (airdrop frame) — section 1
2. Group mining 24 jam — section 2
3. Burn recovery — sudah ada, jangan diutak-atik

---

## 1. Urutan klaim mining 4 jam (5 langkah — jangan ada yang di-skip)
```
GET  /token/check-is-claimable                 → {isClaimable, nextFrame}
  if not isClaimable: simpan nextFrame, keluar (jangan spam)
  if isClaimable:
    a. jitter human-like: sleep random(30..120) detik
    b. RE-CHECK /token/check-is-claimable setelah jeda
         - kalau isClaimable jadi false → frame sudah diklaim dari APK, SKIP (bukan error)
         - kalau masih true → lanjut
    c. TRIGGER ADS: GET /token/get-random-ads-mining-new?totalHhp=1&lastTimeClaim=<lastClaimTime>
         → balikin data.timeRetry (detik); sleep min(timeRetry,60)+5
    d. catat saldo SEBELUM (token.interlinkGoldTokenAmount)
    e. POST /token/claim-airdrop  body {}
    f. catat saldo SESUDAH, log delta — JANGAN cuma percaya HTTP 200
```
- Tanpa langkah **c** (ads), klaim bisa ditolak walau `isClaimable: true`.
- Langkah **a** (jitter) + **b** (re-check) wajib berpasangan: jeda bikin bot mirip manusia,
  re-check mencegah error kalau operator keburu klaim manual dari APK saat bot nunggu.
- `lastClaimTime` ambil dari `token.lastClaimTime` (current-user-full) — BUKAN state lokal,
  supaya sinkron kalau ada klaim dari jalur lain.
- Respons ads `"Already claimed in this frame"` = frame itu sudah diklaim — skip, jangan retry.
- `claim-airdrop` balas 400 `TOO_EARLY` = sudah diklaim (mungkin manual) → perlakukan sebagai
  sukses-diam-diam, lalu sinkron ulang `nextFrame`. Jangan naikkan sebagai error.

## 2. Group mining 24 jam — endpoint TERLEWAT
Bot lama sama sekali tidak menyentuh ini.

```
POST /api/v1/group-mining/get-list-group-mining   body {}   ← WAJIB POST
POST /api/v1/group-mining/claim-group-mining      body {"groupId":"<gid>"}
```
- `GET` versi endpoint yang sama → **404**. Jebakan: kelihatan "endpoint gak ada" padahal
  cuma salah method. **Aturan umum: sebelum menyimpulkan endpoint tidak ada, coba POST.**
- Respons status: `{requesterHasClaimedToday, isClaimable, nextTimeClaim, groups:[{groupId,
  status:'READY_TO_CLAIM', canClaim, counts, recap, totalReward}]}`
- `totalReward` = `min(anggota, maxClaimCount) * rate`. Contoh live: 3 anggota, cap 6 → 72 ITLG.
- Aturan grup: minimum 3 anggota, minimum 2 anggota claim hari sebelumnya.
- `nextTimeClaim` di hari yang sama = **08:00 WIB** keesokan harinya.
- Claim sukses → saldo naik langsung (verified, delta 72 sesuai `totalReward`).

Pola aman (idempoten): baca list dulu → kalau `isClaimable` true, loop grup yang `canClaim`
→ claim per groupId. Kalau false, log `nextTimeClaim` dan berhenti (jangan spam).

## 3. Scheduling adaptif (WAJIB — pengganti pola 30 menit)
Window claim InterLink buka **4 jam sekali** (11:00 / 15:00 / 19:00 / 23:00 / 03:00 / 07:00 WIB).
Bot pola tetap 30 menit **tidak dijamin** mendarat di jendela itu — kasus nyata: cek 10:45
(belum buka) → siklus berikut 11:15 (telat 15 menit, operator sudah claim manual).

Fix terverifikasi:
1. Simpan `nextFrame` dari `check-is-claimable` ke variabel global tiap siklus.
2. `main()`: kalau `nextFrame` > sekarang → tidur sampai **T-90 detik** sebelum window
   (clamp 60s..1800s) supaya token tetap fresh.
3. Kalau window sudah buka/lewat tapi belum claimable → polling **60 detik**.
4. Tanpa `nextFrame` → fallback 30 menit.

**Token lintas jendela:** access token hidup ~30 menit, window 4 jam. Jangan andalkan satu
refresh di T-90s akan hidup sampai claim selesai. Refresh harian wajib dilakukan DI DALAM
`process_account()` (sebelum cek claimable), sehingga siklus polling 60 detik di dalam window
pun otomatis bawa token yang baru. Kalau refresh cuma jalan di luar window, cek pertama saat
window buka bakal pakai token yang mungkin sudah kedaluwarsa.

## Diagnosis cepat "bot bengong, klaim manual jalan"
```python
# 1. token masih hidup? decode exp dari accessToken; exp < now = mati (refresh harusnya jalan)
# 2. server bilang apa? GET /token/check-is-claimable → {isClaimable, nextFrame}
# 3. jangan cuma lihat daemon log — cek juga status akun di APK
```
`lastClaimTime` dari `current-user-full` = jejak paling jujur kapan terakhir klaim
(klaim manual dari APK ikut tercatat di situ).

## Bukti wajib sebelum bilang "beres"
Jangan lapor sukses cuma dari HTTP 200 atau log. Untuk tiap klaim: hitung
**saldo sebelum − saldo sesudah** dan bandingkan dengan `totalReward`/`claimedAmount`.
Delta nol = klaim tidak ke-credit walau status 200.
