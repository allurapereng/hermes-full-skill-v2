# Lab skoring framework (kontrak berkas)

Folder `~/.hermes/labs/uji-framework-agent`. Port stub 8843, port mati untuk kontrol 8844.

## stub_openai.py
Endpoint `POST /v1/chat/completions` yang meniru model:
- ada `tools` dan belum ada hasil tool → balas `tool_calls` `add(19,23)`;
- sudah ada hasil (`role != user`, atau teks `Observation:`) → balas final `hasil=42 selesai`;
- `GET /stat` → `{requests, tool_choice_seen, tool_result_42}`;
- `DELETE /stat` → reset hitungan (pakai sebelum tiap framework agar hitungan tidak tercampur).

## harness.py
`python3 harness.py <nama>` → dict JSON: `venv_build_s, install_s, install_ok, site_mb, smoke_ok, smoke_s,
stdout, stderr`. `site_mb` = total byte `venv/lib` (bobot dependensi). Timeout pasang 240 dtk; kegagalan
pasang tidak menghentikan skrip.

## smoke_<fw>.py
Satu file per framework, isinya: definisi tool `add(a,b)`, satu `run`, cetak `FINAL:`, lalu:
```python
st = json.load(urllib.request.urlopen('http://127.0.0.1:8843/stat'))
assert st['tool_result_42'], st
```
Assertion di `stat` membuat klaim "tool jalan" tidak bergantung pada model menggemakan angka.

## Kartu skor (6 dimensi)
| dimensi | cara ukur | arah |
|---|---|---|
| smoke_ok | harness | lulus = wajib |
| install_ok | harness | lulus = wajib |
| site_mb | harness | kecil lebih baik |
| install_s | harness | kecil lebih baik |
| lisensi | halaman repo/API GitHub | MIT/Apache = netral, NO-LICENSE = minus |
| pesan gagal | kontrol negatif | error eksplisit = plus |

`pick()`: saring yang lulus, urutkan `site_mb` lalu `install_s`. Simpan `skor.jsonl` + versi `pip show`
di sebelah hasil; tanpa versi, skor kedaluwarsa.

## Batas
Stub tidak menguji reasoning, streaming, atau multi-agent. Untuk itu perlu model nyata + tugas
berpasangan (`task + rubrik`), dan biayanya dicatat terpisah.
