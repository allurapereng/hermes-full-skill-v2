# Protocol reverse cepat

> Untuk skill `protocol-reverse`

## Pola layout umum

| Pola | Ciri | Petunjuk |
|------|------|----------|
| Header tetap + body | 2/4 byte pertama panjang | perhatikan apakah panjang termasuk header |
| Magic | tetap, mis. `0xDEAD` | memudahkan resinkronisasi stream |
| TLV | type-length-value berulang | enum type menjadi kamus pesan |
| Protobuf | field number + varint | `protoc --decode_raw` (nama hilang) |
| Frame terenkripsi | entropi tinggi, tanpa URL polos | cari nonce/IV di sekitar |

## Kerangka Python minimal

```python
import struct


def parse_frame(buf: bytes):
    magic, length, msg_type = struct.unpack_from(">IHI", buf, 0)
    body = buf[10:10 + length]
    return {"magic": magic, "type": msg_type, "body": body}
```

## Ekstrak TCP payload dari PCAP

```bash
tshark -r cap.pcap -Y "tcp.port==4433" -T fields -e tcp.payload | head
```

## Catatan protobuf/gRPC

- gRPC: badan pesan didahului 5 byte (1 byte kompresi + 4 byte panjang).
- `protoc --decode_raw` andal untuk field number, nesting, dan wire type; nama field hilang dan
  signed integer/float/packed list sering salah terbaca.
- Field number 19000–19999 dicadangkan.
