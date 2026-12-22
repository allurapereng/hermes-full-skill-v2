# Alokasi bandwidth per pelanggan (kapasitas, jam padat, CIR)

Dipakai saat operator bertanya "per user dikasih berapa Mbps biar tidak lag" atau minta rencana
kapasitas link. Jawabannya selalu: **ukur dulu → anggaran → CIR per paket → plafon agregat → prioritas**.
Urutan ini penting; melompat ke angka per user = menebak.

## 1. Ukur dulu (jangan mengarang beban)

```
/system/clock/print                     # jam LOKAL router — "jam padat" hanya bermakna di zona router
/system/resource/print                  # versi + cpu-load
/interface/print                        # nama antarmuka PERSIS (bisa berawalan "! " atau berakhiran spasi)
/interface/monitor-traffic =interface=<nama> =once=
/ppp/active/print | count-only          # jumlah sesi PPP aktif
/ip/hotspot/active/print | count-only   # jumlah hotspot online
```

Yang diukur: **antarmuka uplink** (sering VLAN di atas sfp/ether — nilai RX = trafik masuk dari ISP =
download pelanggan) dan **antarmuka agregasi ke pelanggan** (TX = trafik keluar ke pelanggan). Dua angka
itu yang dipakai; satuan ditampilkan Mbps.

**Kalau pengukuran jatuh di luar jam padat (biasanya 19:00–22:30 waktu router), katakan apa adanya** dan
pasang perekam, jangan menyajikan angka sepi sebagai puncak. Perekam yang dipakai di proyek ini:
`/root/mikrotik/pantau_bw.py` (PM2 `mikrotik-bw`, satu sampel tiap 5 menit → `data/bw-log-YYYY-MM-DD.csv`:
uplink rx/tx, sisi pelanggan, PPP aktif, hotspot online, cpu). Besok angka puncak jadi fakta, bukan dugaan.

## 2. Anggaran total (plafon keras)

```
kapasitas link            = angka yang diukur di uplink
headroom yang disisakan   = 15% (protokol + burst + cadangan CPU)
plafon pelanggan          = kapasitas − headroom
  ├─ PPPoE   : 60–65% plafon pelanggan  (CIR agregat ≈ 55–60% dari cap-nya)
  ├─ Hotspot : sisanya, CIR agregat ≈ 35–40% dari cap-nya
  └─ server/router internal : prioritas tertinggi, tak ikut berebut
```

## 3. Per pelanggan

- Paket yang **dijual** tetap jadi `max-limit` — jangan turunkan angka jualan untuk mengatasi lag.
- Tambahkan **`limit-at` (CIR)** supaya tidak ada satu pelanggan yang menghabiskan link; CIR ≈ **8–12% dari
  paket** (paket 7–30 Mbps → CIR 0,75–2 Mbps; paket 100 Mbps → CIR 4 Mbps).
- Format `rate-limit` berkelompok: `max-lim burst threshold burst-time priority limit-at` (urutan `rx/tx` =
  **download/upload**). Jangan mengarang urutan baru — **contek bentuk dari profil yang sudah jalan di router itu**
  dan ganti angkanya saja.
- Menambah `limit-at` pada profil PPP langsung mengubah **queue dinamis** pelanggan; tidak memutus sesi,
  jadi bisa diterapkan jam sibuk tanpa reconnect.

## 4. Plafon agregat per sub-jalur — ini yang menghentikan lag

Queue per pelanggan TIDAK membatasi jumlahnya. Tanpa plafon agregat, N pelanggan × max-limit bisa jauh
melebihi link dan yang jujur kena imbas.

```
/queue simple add name="CAP-PPPoE" target=<subnet PPPoE,...> max-limit=<cap>/<cap> limit-at=<CIR>/<CIR> priority=4
/queue simple add name="CAP-HS-vlanX" target=<subnet hotspot X>   max-limit=<cap>/<cap> limit-at=<CIR>/<CIR> priority=5
```

- target boleh beberapa subnet dipisah koma, plus nama antarmuka.
- rumus cepat cap hotspot per VLAN ≈ **0,5 Mbps × jumlah online di VLAN itu** (bukan × jumlah user terdaftar).
- jumlahkan seluruh cap dan pastikan **< plafon pelanggan** bagian 2; kalau lebih, turunkan cap, jangan naikkan link.

## 5. Prioritas (yang membuat tetap enak walau link penuh)

Di RouterOS **angka kecil = didahulukan**: DNS/ICMP/game/VoIP 1–2 · browsing & voucher hotspot 3–4 ·
streaming 5–6 · backup/sinkronisasi 8. Prioritas ikut ditulis di string `rate-limit` profil, dan queue
agregat punya `priority` sendiri.

## 6. CPU sering jadi rem lebih dulu daripada kabel

Ukur `cpu-load` pada trafik yang diketahui, lalu ekstrapolasi (pada CCR tile ≈ **+8% CPU per +100 Mbps**).
Kalau puncak yang diekstrapolasi ≥ **85%**, jawabannya **memisahkan layanan ke router kedua**, bukan
menambah tuning queue. Laporkan core tertinggi + irq, bukan hanya `cpu-load` total
(`references/audit-performa-routeros.md`).

## 7. Batas jujur yang boleh dijanjikan

Dengan N sesi di link L, kecepatan puncak serentak **tidak mungkin** diberikan ke semua orang
(N × paket ≫ L). Yang bisa dijamin adalah **CIR (minimum per orang)** + **keadilan HTB**. Tulis itu apa adanya
ramai; menjanjikan "semua dapat 10 Mbps" adalah janji yang tidak bisa ditepati. Sertakan juga
oversubscription (Σ paket terjual ÷ kapasitas link) sebagai angka penjelas.

## 8. Verifikasi setelah menempel

```
/queue simple print stats where name~"CAP"   # lihat rate vs max-limit (mentok terus = cap terlalu kecil / link memang habis)
/interface monitor-traffic <uplink> once
/tool profile duration=5                     # CPU terbesar ada di fitur apa
```
Jumlah sesi PPP/hotspot harus **tidak berubah** setelah perubahan profil (kalau turun, kembalikan nilainya).
