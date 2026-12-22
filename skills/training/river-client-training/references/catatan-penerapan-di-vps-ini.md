# Catatan penerapan di VPS ini

## Catatan penerapan di VPS ini

- Deskripsi dipendekkan ke 47 karakter karena gerbang mutu Hermes menolak deskripsi >60 karakter; seluruh isi asli tetap utuh di `references/panduan-lengkap.md`.
- River butuh `RIVER_API_KEY`; jangan pernah menaruh kunci di chat — simpan 0600 (mis. `~/.secrets/river.key`) lalu baca via env saat menjalankan skrip latih.

### Verifikasi kunci TANPA membakar GPU

`client.session()` = alokasi GPU **berbayar**. Jangan pernah menguji kunci dengan cara itu. Dua panggilan ini cukup,
instan, dan gratis — jalankan sebelum menyodorkan "kunci siap":

```python
import river_client as river
c = river.Client(api_key=open("/root/.secrets/river.key").read().strip(), endpoint="api.river.ai")
print(c.health_check())        # True = kunci sah
print(c.get_capabilities())    # daftar model yang boleh dipakai
print(c.list_deployments())    # 0 = tidak ada GPU jalan = tidak ada biaya berjalan
```

Hasil pertama di box ini: `health_check True` · **20 model** · 0 deployment. Panggilan berhasil + saldo tidak
terbakar; paket `river-client` 0.23.x jalan apa adanya di Python 3.14 (butuh torch? tidak — modul hanya memperingatkan).

### Skrip siap pakai (letakkan di `/root/river/`, izin 700)

| berkas | fungsi |
|---|---|
| `cek.py` | cek kunci + tarik daftar model ke `model-tersedia.json` — tanpa sesi GPU |
| `sft_contoh.py` | LoRA SFT; **mode uji default**, `--jalan` baru benar-benar melatih |
| `rl_contoh.py` | ringkasan aturan RL (layout pre-shift, LR, `train_unembed`) + kerangka sesi |
| `env.sh` | `export RIVER_KEY_FILE=/root/.secrets/river.key` |

Pola skrip contoh: **argumen `--jalan` sebagai gerbang** supaya perintah uji tidak pernah menagih tanpa sengaja, dan
selalu `with client.session(...)` agar GPU dilepas otomatis walau skrip keluar karena galat.

Pilihan model cepat: `Qwen/Qwen3.6-35B-A3B-FP8` (MoE 35B aktif 3B — paling murah untuk SFT awal) · `Qwen/Qwen3.5-9B`
(uji asap) · `MiMo-V2.6-*-RL` (sudah disiapkan untuk RL) · `Nemotron-3.5-Super-VL` (satu-satunya multimodal) ·
`Kimi-K2.6-262K` / `GLM-5.2-262K` (konteks panjang).

> Panduan asli (README skill ini) ada di `references/readme-panduan.md`.
