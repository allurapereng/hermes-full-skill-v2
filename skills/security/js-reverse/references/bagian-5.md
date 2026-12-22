# Pemetaan tool default lingkungan

Skill ini tidak mengasumsikan nama tool mentah, melainkan memakai tool `js-reverse_*` yang tersedia
di klien saat ini.

Bila tugas menyebut `jshookmcp`, `JS hook`, `CDP`, breakpoint browser, intersepsi jaringan,
SourceMap, atau deobfuscation AST, tetap pakai skill ini; hanya permukaan MCP-nya yang diganti ke
`jshookmcp`, bukan dijadikan pintu masuk baru.

Prasyarat: `jshookmcp` bukan perintah lokal, melainkan MCP server yang harus diunduh, didaftarkan,
dan diaktifkan. Tool baru bisa dipanggil setelah terdaftar di konfigurasi MCP klien (Claude, Codex,
dan lain-lain).

Pemetaan umum:

- `list_scripts` -> `js-reverse_list_scripts`
- `get_script_source` -> `js-reverse_get_script_source`
- `search_in_sources` -> `js-reverse_search_in_sources`
- `break_on_xhr` -> `js-reverse_break_on_xhr`
- `evaluate_script` -> `js-reverse_evaluate_script`
- `get_paused_info` -> `js-reverse_get_paused_info`
- `set_breakpoint_on_text` -> `js-reverse_set_breakpoint_on_text`
- `list_network_requests` -> `js-reverse_list_network_requests`
- `get_request_initiator` -> `js-reverse_get_request_initiator`
- `get_websocket_messages` -> `js-reverse_get_websocket_messages`
- `take_screenshot` -> `js-reverse_take_screenshot`
- `new_page` -> `js-reverse_new_page`
- `navigate_page` -> `js-reverse_navigate_page`
- `select_page` -> `js-reverse_select_page`
- `select_frame` -> `js-reverse_select_frame`
- `pause/resume` -> `js-reverse_pause_or_resume`

Bila prefix tool berubah, perbarui bagian ini dulu; jangan menebak saat eksekusi.

### Posisi jshookmcp

- Peran: permukaan eksekusi tambahan untuk `js-reverse`, bukan pengontrol utama
- Cocok untuk: otomasi browser, debug CDP, JS hook, intersepsi jaringan, rekonstruksi SourceMap,
  pemahaman dengan AST
- Prasyarat: unduh dan daftarkan `@jshookmcp/jshook` di konfigurasi MCP klien, lalu aktifkan
- Pintu masuk yang disarankan: tetap `Observe → Capture → Rebuild`, hanya fase Observe/Capture
  memakai kemampuan browser dan hook jshookmcp
- Hubungan dengan anything-analyzer: keduanya bisa melakukan forensik sisi browser/jaringan;
  anything-analyzer lebih ke tangkapan paket dan analisis HTTP, jshookmcp lebih ke runtime JS, CDP,
  hook, dan pemahaman source
