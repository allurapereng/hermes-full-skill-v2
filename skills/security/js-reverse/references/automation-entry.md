# Pintu masuk otomasi

Urutan pembuka yang disarankan:

1. `js-reverse_new_page` atau `js-reverse_navigate_page` untuk membuka halaman
2. `js-reverse_list_network_requests` untuk melihat request terbaru
3. `js-reverse_get_request_initiator` untuk mencari call stack
4. `js-reverse_list_scripts` untuk menentukan cakupan script
5. `js-reverse_search_in_sources` untuk mencari path request, nama parameter, nama fungsi
6. Bila perlu `js-reverse_break_on_xhr` atau `js-reverse_set_breakpoint_on_text`

Default: jangan langsung menebak bagaimana melengkapi `window`, `document`, `navigator`.
