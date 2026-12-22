# Ringkasan Analisis Ekstensi

| Field | Sinyal risiko |
|-------|---------------|
| `host_permissions` `<all_urls>` | bisa baca/ubah situs mana pun |
| `webRequestBlocking` (MV2) | modifikasi trafik gaya MITM |
| `nativeMessaging` | keluar dari browser ke binary lokal |
| `externally_connectable` | halaman web bisa memicu ekstensi |
| `debugger` | kontrol penuh atas tab |
| `cookies` + `*://*/*` | eksfiltrasi sesi |

MV3: perhatikan daur hidup `service_worker` dan `declarative_net_request` (ruleset statis),
serta larangan eksekusi kode jarak jauh.
