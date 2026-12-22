# Resep: ganti otak utama + pengawas otomatis

## 1. Tambah provider ke panel (potongan yang terbukti)

```python
import json, os, time
p = 'data/providers.json'
d = json.load(open(p))
unc = [m for m in [x['id'] for x in json.load(open('models.json'))['data']]
       if any(k in m.lower() for k in ('uncensored', 'heretic', 'dolphin'))]
d['venice'] = {
    'nama': 'VINICE AI',
    'base_url': 'https://api.venice.ai/api/v1',
    'api_key': open('/root/.secrets/venice.key').read().strip(),
    'models': unc,
    'aktif': True, 'utama': False,
    'dipasang': time.strftime('%Y-%m-%d %H:%M'),
    'uji_timeout_ms': 60000,
    'hanya_uncensored': True,
    'catatan': 'kunci 200 di /models; chat masih <sebab> -> naikkan limit dulu',
}
json.dump(d, open(p, 'w'), indent=1); os.chmod(p, 0o600)
```

Lalu `URUT` di kode panel (mis. `const URUT = ['venice', 'jerouter', 'river', 'zai', 'wiro']`) dan restart via PID.
Verifikasi: `node -e "const p=require('./lib/providers'); console.log(p.daftar().venice.models.length)"`.

## 2. Pindahkan otak utama (perintah + bukti)

```bash
cp ~/.hermes/config.yaml ~/.hermes/config.yaml.bak-<tag>-$(date +%Y%m%d-%H%M)
hermes config set model.default   "<id-model>"
hermes config set model.base_url  "https://<host>/v1"
hermes config set model.api_key   "$(cat /root/.secrets/<nama>.key)"
grep -nA4 '^model:' ~/.hermes/config.yaml | sed -e 's/\(api_key:\).*/\1 ***/'
hermes -z "Balas tepat satu kata: SIAP-<PENANDA>" --yolo      # BUKTI otak baru dipakai
```

Catatan: `model.api_key` yang diset lewat CLI disimpan ke `.env` (mis. `HERMES_MODEL_API_KEY`) dan config menyimpan
`${HERMES_MODEL_API_KEY}` — itu benar, bukan kegagalan. Cadangan untuk kembali: salinan config yang dibuat di langkah 1
+ kunci penyedia lama yang masih ada di `.env` (`HERMES_CUSTOM_<NAMA>_API_KEY`).

## 3. Pengawas (watchdog) — bentuk yang dipakai

```python
while not os.path.exists(STOP):
    ok, ket = uji_chat_mini()          # 1 pesan, max_tokens kecil, timeout 45 s
    otak = baris_default_di_config()
    if not ok and otak == MODEL_UTAMA:
        if alihkan_ke_cadangan():     # config set x3 ke penyedia cadangan
            tg("🔴 <b>Provider utama gagal</b>\nOtak dialihkan otomatis ke <code>cadangan</code>.\nSebab: " + ket[:150])
    elif ok and otak != MODEL_UTAMA and belum_lapor_hari_ini():
        tg("🟢 <b>Provider utama hidup lagi</b> — otak masih di cadangan. "
           "Kalau mau pindah, bilang: <b>nyalakan <NAMA></b>.")
    for _ in range(60):               # ~10 menit, cek STOP tiap 10 dtk
        if os.path.exists(STOP): break
        time.sleep(10)
```

Aturan yang membuat pengawas ini tidak jadi masalah baru:
- **Hanya memindahkan otak kalau otak SEDANG di provider itu.** Tanpa syarat ini, provider cadangan yang kebetulan
  sedang limit juga akan ditendang bolak-balik.
- **Sekali notif per kejadian** (state berkas); notif berulang tiap putaran = spam yang dibenci operator.
- **Jangan pernah auto-pindah kembali** ke provider utama yang baru pulih — kirim tawaran, biarkan operator memutuskan.
- Saklar berhenti berbasis berkas + log ber-timestamp tiap putaran; "pengawas jalan" dibuktikan dari baris log baru,
  bukan dari ada-tidaknya proses.

## 4. Pesan konfirmasi ke operator saat menambah provider

Kutip: nama provider · base_url · jumlah model + aturan saringnya · nama-nama tombol · status uji nyata
(`/models` vs chat) · satu langkah yang harus dilakukan operator bila masih dibatasi. Kirim lewat bot panel itu sendiri
(token dari `data/token_bot.txt`), dan catat `message_id` sebagai bukti terkirim.
