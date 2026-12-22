---
name: protocol-reverse
description: "Use when decoding unknown binary or network protocols."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, reverse, protocol, pcap, protobuf, tshark]
triggers:
  - "reverse protokol biner kustom"
  - "bedah pcap / gRPC / protobuf"
  - "buat dissector atau parser frame"
dependencies: [tshark, python3, protoc, kaitai-struct-compiler]
metadata:
  hermes:
    category: security
    tags: [protocol, reverse-engineering, pcap, serialization]
    related_skills: [digital-forensics, js-reverse, ot-ics, malware-analysis]
---

# Protocol Reverse Engineering

Reverse protokol = mengubah byte menjadi **struktur** dan **state machine**. Tujuannya bukan sekadar
menempelkan hex, tetapi menghasilkan tabel pesan, decoder yang bisa dijalankan ulang, dan bukti
yang bisa dicek orang lain.

## When to use

- Ada TCP/UDP kustom, MQTT/WebSocket, gRPC/Protobuf, atau format serialisasi yang belum diketahui.
- Ada PCAP/PCAPNG dan perlu memetakan field, panjang, checksum, dan urutan handshake.
- Perlu membuat parser atau dissector untuk memverifikasi hipotesis.
- Bukan untuk: signature parameter HTTP/JS murni (pakai `js-reverse`); TLS yang belum didekripsi
  (perlu keylog dulu); forensik disk/memori (pakai `digital-forensics`); protokol standar yang
  sudah terdokumentasi (baca spesifikasinya dulu).

## Pagar & batas

- Hanya trafik/sampel yang diizinkan menangkap; jangan menyadap jaringan orang lain.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Data pengguna di payload diredaksi; simpan bukti mentah di direktori terbatas.
- Jangan menjalankan parser buatan sendiri terhadap data tak terpercaya tanpa sandbox (fuzz/overflow).
- Klaim enkripsi/keamanan harus disertai bukti; "terlihat acak" bukan bukti.

## Langkah kerja

1. **Kumpulkan bahan.** PCAP, export proxy, log klien, atau biner klien. Catat titik capture dan
   apakah TLS diputus (mis. `SSLKEYLOGFILE`).
2. **Triage dengan tshark.** Hitung sesi, lihat payload per stream, tentukan arah dan periode.
   ```bash
   tshark -r cap.pcapng -q -z conv,tcp
   tshark -r cap.pcapng -Y "tcp.stream==3" -T fields -e tcp.payload | head
   ```
3. **Cari bingkai.** Apakah ada magic, panjang tetap, TLV, atau field panjang di awal? Perhatikan
   endianness. Potong payload dan bandingkan beberapa pesan sejenis untuk menemukan byte tetap dan
   byte yang berubah (counter/ID).
4. **Susun hipotesis layout.** Tulis dugaan header (offset, ukuran, arti) di kertas/tabel. Uji
   dengan beberapa sampel: apakah panjang body cocok dengan field length? Apakah checksum masuk akal?
5. **Protobuf/gRPC.** Untuk gRPC, badan pesan diawali 5 byte (1 byte compression + 4 byte panjang).
   Setelah dipotong:
   ```bash
   protoc --decode_raw < body.bin
   ```
   Perhatikan: field number, nesting, dan wire type bisa dipercaya; **nama hilang**, dan signed
   integer, float, packed list, serta string pendek sering salah dibaca. Verifikasi dengan sampel
   yang diketahui.
6. **Buat decoder.** Pilih Kaitai Struct (`.ksy` → library) untuk format yang akan dipakai berulang,
   atau Python `struct` untuk cepat. Simpan sebagai skrip yang bisa dijalankan ulang.
7. **Rekonstruksi state machine.** Connect → Auth → Ready → Request/Response → Close; tandai
   heartbeat, retry, dan urutan nomor. Tulis tabel pesan (nama, opcode, field, tipe).
8. **Verifikasi.** Decode ulang minimal 3 capture berbeda; bandingkan dengan perilaku klien.
   Sertakan kontrol negatif (frame rusak harus gagal, bukan asal diterima).

## Contoh

```bash
# Payload TCP per stream
tshark -r cap.pcapng -T fields -e frame.number -e ip.src -e tcp.srcport -e tcp.len \
  -e tcp.payload -Y "tcp.port==9000" | head -20

# gRPC: buang 5 byte prefix lalu decode protobuf tanpa schema
python3 - <<'PY'
data = open("body.bin","rb").read()
open("grpc_body.bin","wb").write(data[5:])
PY
protoc --decode_raw < grpc_body.bin

# Kaitai: kompilasi .ksy menjadi parser Python
kaitai-struct-compiler -t python proto.ksy
python3 -c "from proto import Proto; print(Proto.from_file('frame.bin'))"
```

```python
# Kerangka parser dengan validasi panjang
import struct

def parse_frame(buf: bytes):
    if len(buf) < 10:
        raise ValueError("terlalu pendek")
    magic, length, msg_type = struct.unpack_from(">IHI", buf, 0)
    if magic != 0xDEADBEEF:
        raise ValueError(f"magic salah: {magic:#x}")
    if 10 + length > len(buf):
        raise ValueError("length melebihi buffer")
    return {"type": msg_type, "body": buf[10:10 + length]}

print(parse_frame(open("frame.bin", "rb").read()))
```

## Edge case

- **TLS tanpa kunci:** payload tampak acak; jangan decode. Minta `SSLKEYLOGFILE` atau dekripsi di
  klien uji.
- **Fragmentasi/retransmisi:** payload TCP per segmen bukan per pesan; gunakan reassembly
  (`tshark` stream) atau framing sendiri.
- **Endianness:** panjang dan CRC bisa little-endian walau magic big-endian.
- **Length termasuk/tidak termasuk header:** selisih 2–8 byte ini penyebab umum "parser hampir benar".
- **Kompresi:** zlib/lz4 di dalam frame; jika entropy tinggi dan panjang tidak cocok, coba dekompresi.
- **Protobuf tanpa schema:** `--decode_raw` menampilkan angka; `sint32` zigzag dan `fixed32` bisa
  terbaca sebagai tipe lain. Jangan menganggap field 1 selalu string.
- **gRPC streaming:** beberapa pesan dalam satu koneksi; parse berulang dengan panjang masing-masing.
- **Field number terlarang:** 19000–19999 dicadangkan di Protobuf; jika muncul, curigai bukan protobuf.
- **Dissector salah parse:** Wireshark bisa "mengakui" port dan menampilkan sampah; matikan dissector
  (`-d tcp.port==9000,data`) untuk melihat byte mentah.

## Kriteria selesai

- [ ] Tabel pesan (nama/opcode/field/tipe) atau diagram state machine tersedia.
- [ ] Minimal satu decoder yang bisa dijalankan ulang, dengan validasi panjang/magic.
- [ ] Bukti hex dan hasil decode disertakan (diredaksi).
- [ ] Hipotesis alternating diuji dengan kontrol negatif (frame rusak ditolak).
- [ ] Asumsi (endianness, checksum, field number) dicatat; yang belum pasti ditandai.

## Sumber

- Wireshark/tshark `-T fields` dan `tcp.payload`:
  https://ask.wireshark.org/questions/40289/how-to-display-the-full-tcp-payload-from-a-pcap-using-tshark
  (dicari) — contoh praktis ekstraksi payload.
- `protoc --decode_raw` tanpa `.proto`:
  https://rea-reverse.com/en/decode-protobuf-without-proto (dibuka 2026-12-21) — field number dan
  wire type andal; nama hilang; signed int/float/packed list mudah salah baca; gRPC 5-byte prefix.
- Kaitai Struct User Guide: https://doc.kaitai.io/user_guide.html (dibuka 2026-12-21) —
  `.ksy` → library (Python/Go/Java, dll.) dengan `kaitai-struct-compiler`.
- Cheat sheet internal: `references/protocol-workflow.md`.
