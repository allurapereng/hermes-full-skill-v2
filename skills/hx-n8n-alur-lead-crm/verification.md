### RUN 1 — q=cimahi (positif)
      "lastNodeExecuted": "Kirim ke CRM"
  "status": "success",
-- CRM setelah run 1:
{"count": 2, "leads": [{"id": 1, "name": "Toko Bunga Melati", "phone": "+62811-0003", "city": "Cimahi", "source": "gmaps-stub", "created_at": "2026-12-19 22:59:23"}, {"id": 2, "name": "Laundry Kilat", "phone": "+62811-0004", "city": "Cimahi", "source": "gmaps-stub", "created_at": "2026-12-19 22:59:23"}]}
### RUN 2 — q=tidakada (kontrol negatif)
sumber kosong: {"total":0,"items":[]} [line 3]
sumber kosong: {"total":0,"items":[]} [line 3]
-- CRM tetap:
count 2

### RUN 3 — ulang q=cimahi (idempoten)
  "status": "success",
-- CRM setelah ulang:
count 2
