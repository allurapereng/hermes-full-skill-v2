## Arsitektur yang terbukti
```
app/telinga.py       pump.fun WS logsSubscribe (paling cepat, gratis)
app/telinga_poll.py  gecko (semua DEX + robinhood), stonkfun, dexscreener, jupiter
app/gerbang.py       RDAP umur domain, fxtwitter umur akun X, audit mint/freeze, pemegang
app/meta.py          metadata token -> domain / X / Telegram (JSON + regex fallback)
app/dexpaid.py       cache 60s daftar boost/profil Dexscreener
app/skor.py          skor 1-100 + 4 label
app/tampilan.py      rangkai notif eye (murni string, fail-soft)
app/store.py         SQLite: koin, jejak pemakaian (domain/x/nama/tg/creator), wallet jahat
app/panel.py         bot Telegram: 4 menu + /status /scan /larp /jahat
app/mesin.py         orkestrator: antrean + pekerja paralel + rem notif
```

