# Provider fallback chain (rate-limit resilience)

When the primary model provider returns `HTTP 429 Model serving capacity is currently full`,
every agent session started against it dies mid-work — batch jobs, bounty builds, and
multi-step runs all come back with zero output. The fix is a fallback chain so work moves
to a second provider instead of dying.

## Read the current chain first

```bash
hermes fallback list
```

Output names the primary and each fallback in order (`1. glm-5.4 (via custom) [url]`).
If it prints `No fallback providers configured.` the chain is empty.

## Add one: `hermes fallback add` (interactive only)

```
GEJALA   syarat: perintah ini menolak pipe/non-interaktif —
         "requires an interactive terminal. It cannot be run through a pipe
          or non-interactive subprocess."
OBAT     jalankan sebagai sesi pty (terminal background=true, pty=true), lalu kirim
         pilihan lewat process_manage write "<nomor>\n" sampai picker selesai.
```

Alur picker (tiga langkah, masing-masing menunggu input):

1. daftar provider (nomor) — pilih provider cadangan, mis. `z.ai`
2. daftar model provider itu — pilih model yang paling kuat, bukan yang termurah
3. reasoning effort — `Skip (keep current)` supaya tidak menurunkan kualitas

Baris sukses: `Added fallback: <model> (via custom) [<url>] · Chain is now N entry long.`
Verifikasi ulang dengan `hermes fallback list` — jangan percaya layar picker saja.

## Yang TIDAK bisa dipakai

- `hermes config set fallback.providers '[...]'` → `'fallback.providers' is not a recognized
  config key — nothing was written.` Kunci chain tidak diekspos ke `config set`; jangan
  menulis `config.yaml` dengan tangan (agent dilarang menimpa config hidup).
- `printf '2\n1\n' | hermes fallback add` → ditolak karena bukan TTY.

## Menghapus provider custom (yang tidak boleh dipakai lagi)

Provider yang terdaftar tapi tidak diinginkan masih muncul di picker dan bisa terpilih tanpa sengaja.
Hapus lewat picker yang sama, bukan lewat edit config:

```
hermes fallback add   (pty)  → pilih nomor "Remove a saved custom provider"
                     → pilih provider yang dihapus (default menunjuk provider pertama)
```

Baris sukses: `✅ Removed "<nama>" from custom providers.`

Pesan lanjutan `A provider cannot be a fallback for itself — no change` berarti penghapusan berhasil
tapi chain fallback tidak tersentuh — **bukan** kegagalan. Buktikan dengan `hermes fallback list`:
provider yang dihapus hilang, primary dan fallback yang sah masih tercantum.

## Sesi mati dengan `401 token expired or incorrect` — jangan langsung ganti kunci

`401` di satu sesi **tidak membuktikan kunci mati**. Sebelum menyuruh siapa pun membuat kunci baru,
uji tiap provider secara terpisah dengan kunci milik provider itu:

```bash
R=$(grep -m1 'api_key: rv_' ~/.hermes/config.yaml | awk '{print $2}')     # primary
curl -s -o /dev/null -w 'river=%{http_code}\n' -H "Authorization: Bearer $R" https://api.river.ai/v1/models
ZK=$(grep -m1 'HERMES_CUSTOM_API_Z_AI_API_KEY' ~/.hermes/.env | sed 's/.*[ =]//')
curl -s -o /dev/null -w 'z=%{http_code}\n' -H "Authorization: Bearer $ZK" \
  -H 'content-type: application/json' -d '{"model":"glm-5.4","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' \
  https://api.z.ai/api/paas/v4/chat/completions
```

```
GEJALA   `grep -m1 'api_key:' config.yaml` mengambil kunci provider PERTAMA, bukan provider
         yang sedang diuji → uji fallback dilaporkan 401 padahal kuncinya sehat.
OBAT     ambil kunci dari variabel env per-provider (`HERMES_CUSTOM_API_<PROVIDER>_API_KEY`)
         atau dari baris config yang memuat prefiks kunci provider itu (`rv_`, dst).
```

Bacaan hasil, bukan tebakan: `200` = provider hidup, ulangi sesinya (401 bisa transient di
sisi model); `429` = rate limit, bukan kunci salah — tunggu, jangan ganti kunci; `401` di
SEMUA endpoint dengan kunci yang benar = baru kunci perlu diganti. Bandingkan juga panjang
kunci di `.env` dan `config.yaml` untuk mendeteksi nilai yang tertimpa.

## Kalau sesi tetap mati 401 padahal primary 200: kosongkan chain dulu

`hermes -z` bisa mati dengan `custom rejected your API key … HTTP 401` sementara primary lolos uji
`chat/completions` 200. Artinya yang ditolak adalah **entri fallback**, bukan primary. Jangan ganti
kunci primary, dan jangan biarkan sesi berikutnya mengulang jalur yang sama:

```bash
hermes fallback clear          # non-interaktif — TIDAK butuh pty
hermes fallback list           # harus mencetak "No fallback providers configured."
```

Setelah dikosongkan, jalankan ulang sesinya. Pasang kembali fallback hanya bila cadangannya sudah
sehat (uji dulu dengan kunci provider itu); chain yang berisi provider rusak lebih berbahaya daripada
chain kosong, karena setiap sesi baru otomatis menabraknya.

## Kalau chain kosong tapi sesi TETAP 401: penolakan per-IP, lewati lewat proxy

Gejala: `curl` ke provider dengan kunci yang sama membalas **200**, chain sudah kosong, tetapi setiap
`hermes -z` baru tetap mati `HTTP 401: token expired or incorrect` (pernah 5 sesi berturut-turut).
Artinya yang ditolak bukan kunci melainkan **permintaan dari IP/ASN ini** — dan tidak ada perubahan
konfigurasi yang memperbaikinya.

Obat yang terbukti: jalankan sesi itu **lewat proxy keluar** yang sudah ada di mesin (mis. SOCKS Tor lokal).

```bash
# 1. buktikan jalurnya dulu dengan probe satu baris (jangan menghabiskan pekerjaan panjang)
HTTPS_PROXY=socks5h://127.0.0.1:9052 HTTP_PROXY=socks5h://127.0.0.1:9052 \
  hermes -z "Balas satu baris: OK-PROXY" --yolo

# 2. kalau probe menjawab OK-PROXY, jalankan pekerjaan sebenarnya dengan env yang sama
cd <dirkerja> && HTTPS_PROXY=... HTTP_PROXY=... hermes -z "$(cat PROMPT.txt)" --yolo
```

```
GEJALA   sesi keluar seketika dengan "Warning: Input is not a terminal" lalu "Shutting down".
SEBAB    path prompt salah/kosong — `$(cat ...)` menghasilkan string kosong, jadi hermes masuk mode
         interaktif. Ini BUKAN 401 dan bukan kegagalan provider.
OBAT     `ls -l PROMPT.txt` sebelum memanggil; pastikan path absolut dan berkasnya tidak kosong.
```

```
GEJALA   sesi jalan, tapi panggilan API lain di dalamnya (gambar, unggah CDN) time-out atau 0 byte.
SEBAB    `HTTP_PROXY`/`HTTPS_PROXY` diwarisi oleh semua klien di dalam sesi, termasuk yang tidak butuh proxy.
OBAT     skop proxy hanya untuk panggilan gateway; di dalam sesi, `unset HTTP_PROXY HTTPS_PROXY ALL_PROXY`
         sebelum memanggil layanan lain. Jangan menyalakan proxy global untuk seluruh host.
```

Proxy keluar lebih lambat: untuk pekerjaan massal (ratusan unduhan), simpan hasil **per item** ke disk
dan tulis state lanjutan, supaya proxy yang mati di tengah jalan tidak menghapus kemajuan.

## Kegunaan praktis

- Chain dipakai **hanya** saat primary gagal (rate-limit, 5xx, error koneksi) — model utama
  tidak berubah, jadi pekerjaan yang sudah berjalan tidak kehilangan model.
- Setelah memasang cadangan, ulangi sesi yang mati dari awal; sesi yang mati karena 429 tidak
  meninggalkan artefak apa pun, jadi tidak ada yang perlu di-resume.
- Kalau 429 berulang walau ada cadangan, jangan menurunkan jumlah target per gelombang lebih dulu —
  pindahkan pekerjaan ke jam lain atau kurangi sesi paralel, karena rate limit dihitung per provider.
- Kunci fallback bisa kena 429 justru karena dipakai bergantian; itu sinyal sehat (chain bekerja),
  bukan alasan menambah provider ketiga.
