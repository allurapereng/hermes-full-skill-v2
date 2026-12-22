# Memisahkan layanan ke dua router (hotspot di router A, PPPoE di router B)

Dipakai saat operator punya dua perangkat dan ingin bebannya dipisah — biasanya karena CPU router yang
jalan sudah tinggi, bukan karena bandwidth kurang. Urutannya: **petakan → pilih jalur terbesar → transit →
pindah data → migrasi per kelompok → matikan yang lama**. Jangan dibalik.

## 1. Petakan dulu (layanan menempel di antarmuka mana)

```
/interface/pppoe-server/server/print     # ROS6; di ROS7 /interface/pppoe-server/ + /ppp/aaa
/ip/dhcp-server/print                    # server mana di antarmuka/VLAN mana
/ip/hotspot/print                        # hotspot di VLAN mana
/ip/address/print                        # L3 ada di antarmuka mana
/ip/pool/print                           # pool per VLAN
/ppp/active/print | count-only           # sesi per jalur
/ip/hotspot/active/print                 # idem; lihat kolom server/VLAN
```

Cari fakta ini lebih dulu: **satu antarmuka (sering `ether3` + trunk VLAN) biasanya melayani hotspot DAN
PPPoE sekaligus**. Menyalin/memindahkan antarmuka = memindahkan kedua layanan.

## 2. Pindahkan LAYANAN, bukan antarmuka

Yang ikut pindah untuk satu jalur PPPoE:

| objek | cara pindah |
|---|---|
| pppoe-server | `add service-name=<nama> interface=<vlan> ...` di router baru, `disable` yang lama |
| DHCP server + pool + network | buat ulang di router baru, **hapus/nonaktifkan di yang lama** |
| `ppp secret` + `ppp profile` | `/ppp secret export file=…` + `/ppp profile export file=…` → salin → `/import` |
| queue per pelanggan | TIDAK perlu dibuat: lahir **dinamis** dari `rate-limit` profil PPP |

Pilih jalur dengan sesi terbanyak lebih dulu (biasanya VLAN PPPoE ≫ VLAN hotspot untuk PPPoE): memindahkan
satu jalur itu sudah melepas mayoritas beban, tanpa menyentuh hotspot sama sekali.

## 3. Transit & NAT

```
router-A: /ip address add address=10.10.99.1/30 interface=<port ke B>
router-B: /ip address add address=10.10.99.2/30 interface=<port ke A>
router-B: /ip route add dst-address=0.0.0.0/0 gateway=10.10.99.1
router-B: /ip firewall nat add chain=srcnat action=masquerade out-interface=<port ke A>
```

Pilih SATU titik NAT. NAT di B (seperti di atas) = A tidak perlu route balik. Kalau NAT dipusatkan di A,
tambahkan route balik ke subnet pelanggan di A **dan matikan masquerade di B** — dua NAT sekaligus bukan
salah fatal tapi menyulitkan pelacakan sumber.

## 4. Migrasi bertahap (jangan sekaligus)

1. `/export file=<nama>` di router lama dulu.
2. Pasang router baru, tempel konfigurasinya, uji `ping` ke gateway dan ke internet.
3. **Satu pelanggan sukarela**: nonaktifkan secret-nya di router lama, minta dia reconnect, pastikan dapat IP dari pool yang benar.
4. Pindah **per kelompok nama**, satu kelompok per malam. Nama secret di jaringan nyata biasanya sudah
   berkelompok per POP (`pereng-*`, `pakel-*`, `nglengki-*`, `pop-*`) — pakai itu, jangan acak per orang.
5. Setelah semua kelompok hijau, baru `disable` pppoe-server + DHCP server jalur itu di router lama.

## 5. Verifikasi

```
/ppp active print count-only          # di kedua router: jumlah total harus TETAP sama dengan sebelum
/tool profile duration=5              # CPU router lama harus turun, router baru naik
/ip address print                     # pastikan tidak ada DHCP/pool kembar di VLAN yang sama
```

## Jebakan yang memakan waktu

- **DHCP/pool kembar di VLAN yang sama** → IP bentrok dan pelanggan acak. Pindahkan, jangan salin, dan
  jangan biarkan dua L3 hidup di satu broadcast domain.
- **Dua pppoe-server di broadcast domain yang sama** (lama belum dimatikan) → dua PADO, pelanggan masuk
  ke router acak. Matikan jalur lama lebih dulu untuk VLAN itu.
- **Profil isolir (rate-limit 2k/2k dsb) wajib ikut pindah**; kalau tertinggal, pelanggan telat bayar
  kehilangan isolasi setelah pindah.
- **Queue agregat per subnet** (lihat `alokasi-bandwidth-per-user.md`) harus ikut dipindah/dibuat di router
  baru, dan dihapus dari router lama — kalau tidak, plafon ikut hilang bersama layanannya.
- **Jangan pakai sintaks ROS7** (`/interface/bridge/vlan`, `/ipv6/firewall/raw`) di router yang masih 6.x.
- Setelah pindah, beban CPU router lama **turun** — kalau tidak turun, berarti jalur lama masih melayani
  (cek `count-only` di kedua sisi sebelum mencari sebab lain).
