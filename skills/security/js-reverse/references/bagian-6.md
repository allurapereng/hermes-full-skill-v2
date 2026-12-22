## Alur kerja lima fase

### 1. Observe

Tujuan: pastikan dulu request target, script terkait, dan kandidat fungsi — jangan menebak environment.

Aksi default:

- Buka halaman target dengan `js-reverse_new_page` atau `js-reverse_navigate_page`
- Cari request target dengan `js-reverse_list_network_requests`
- Lacak pemanggil dengan `js-reverse_get_request_initiator`
- Persempit script dengan `js-reverse_list_scripts` dan `js-reverse_search_in_sources`

Wajib menghasilkan:

- URL atau ciri request target
- Petunjuk initiator
- URL script yang dicurigai
- Catatan tugas awal

### 2. Capture

Tujuan: sampling minimal untuk request target — sampel parameter, urutan pemanggilan, bukti runtime.

Aturan:

- Utamakan `js-reverse_break_on_xhr`
- Utamakan `js-reverse_evaluate_script` untuk pengamatan runtime ringan
- Setelah kena breakpoint, lihat `js-reverse_get_paused_info` dulu
- Bila perlu, baru `js-reverse_set_breakpoint_on_text`

### 3. Rebuild

Tujuan: mengubah bukti halaman menjadi bahan reproduksi Node yang bisa diiterasi di lokal.

Aturan:

- Patch environment lokal harus berdasar pada bukti pengamatan halaman
- Jangan mengisi `window`/`document`/`navigator`/`crypto`/`storage` berdasar dugaan
- Catat satu keputusan patch kausal minimal setiap iterasi

### 4. Patch

Tujuan: menambah environment sesuai error dan divergensi pertama sampai skrip lokal stabil
menghasilkan parameter target.

Aturan:

- Lihat apa yang kurang, baru tambahkan
- Satu keputusan patch minimal sekali jalan
- Uji ulang segera setelah setiap patch
- Setiap patch ditulis ke catatan tugas

### 5. DeepDive

Tujuan: setelah berjalan lokal, lakukan deobfuscation, pemulihan alur kontrol, dan pembersihan
logika bisnis.

Aturan:

- Bila tugas hanya butuh satu signature, fase ini boleh diturunkan prioritasnya
- Bila algoritma akan dipakai ulang jangka panjang, fase ini wajib
- Bypass obfuscation: JSVMP → `E-js-vmp`; CFF + string array → `E-js-deobf`;
  anti-debug DevTools/debugger → `E-js-anti-debug`. Tabel pemicu lengkap ada di
  `../reverse-engineering/references/nonpe-format-cookbook.md`; detail AST di
  `references/ast-deobfuscation.md`.
