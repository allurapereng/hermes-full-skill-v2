# Bukti bayar bertanda tangan, identitas agen, dan halaman indeks publik

Tiga hal yang membuat penjual x402 terlihat "nyata" di mata pembeli, crawler, dan registri agen.

## 1. Receipt Ed25519 di setiap pembayaran sukses

Pembeli menerima bukti yang bisa diverifikasi tanpa mempercayai server kita.

**Buat kunci sekali** (PHP punya sodium; tidak perlu paket tambahan):

```php
$kp = sodium_crypto_sign_keypair();
file_put_contents('/etc/x402/receipt.key', sodium_crypto_sign_secretkey($kp));
chmod('/etc/x402/receipt.key', 0640);
chown('/etc/x402/receipt.key', 'root');      // grup www-data
chgrp('/etc/x402/receipt.key', 'www-data');
file_put_contents('/etc/x402/receipt.pub', sodium_crypto_sign_publickey($kp));
file_put_contents('<docroot>/.well-known/receipt-key.txt',
  "ed25519 ".base64_encode(sodium_crypto_sign_publickey($kp))."\n");
```

**Pasang di gerbang**, tepat di titik `return` setelah settle berhasil (bukan di awal, bukan per endpoint):

```php
$d = array('v'=>1, 'resource'=>x402_self_url(), 'price_usd'=>$usd,
           'tx'=>$settle['transaction'] ?? null, 'network'=>$settle['network'] ?? 'eip155:8453',
           'payer'=>$settle['payer'] ?? null, 'facilitator'=>$nama_fasilitator, 'at'=>gmdate('c'));
$m = json_encode($d, JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE);
$sig = sodium_crypto_sign_detached($m, file_get_contents('/etc/x402/receipt.key'));
header('X-X402-RECEIPT: '.base64_encode(json_encode(array('receipt'=>$d,'sig'=>base64_encode($sig),'alg'=>'ed25519'))));
```

**Uji = bayar sungguhan**, lalu verifikasi tanda tangannya (bukan hanya "header ada"):

```php
$ok = sodium_crypto_sign_verify_detached(base64_decode($d['sig']),
        json_encode($d['receipt'], JSON_UNESCAPED_SLASHES|JSON_UNESCAPED_UNICODE), $pub);
```

Jebakan yang sudah menggigit:

- **Kunci 0600 milik root TIDAK terbaca PHP-FPM (www-data).** `file_get_contents` gagal senyap, fungsi receipt
  berhenti lebih awal, dan pembayaran tetap 200 tanpa header — gejalanya "kode benar, header tidak muncul".
  Kunci rahasia di `/etc/x402/` selalu `0640 root:www-data`; kunci publik `0644`.
- **Jangan menyimpulkan gerbang rusak dari galat fasilitator.** `verification_failed` dengan detail
  `insufficient_balance` berarti dompet PEMBELI habis, bukan kode salah. Cek saldo USDC dompet uji sebelum
  menyalahkan gerbang, lalu isi dari dompet penjual (dompet penjual butuh ETH untuk gas).
- Field receipt jangan memuat data yang berubah setelah settle (mis. harga katalog saat dibaca ulang):
  sertakan `price_usd` yang benar-benar ditagih pada panggilan itu.

## 2. Agent card A2A + registri agen

Penjual yang juga "agen" butuh dokumen identitas, bukan hanya katalog produk.

| Berkas | Isi minimum |
|---|---|
| `/.well-known/agent-card.json` | `name`, `description`, `url`, `version`, `protocolVersion` (0.3.0), `capabilities`, `defaultInputModes`/`defaultOutputModes`, `skills[]` (id, name, description, tags, examples), `payments`/`x402` (network + payTo + price) |
| `/.well-known/agent.json` | salinan bentuk lebih ringkas untuk crawler lama |

Pendaftaran ke registri A2A (tanpa login):
`POST https://a2aregistry.org/api/agents/register` body `{"wellKnownURI":"https://<host>/.well-known/agent-card.json"}`.
Balasan = echo kartu; **itu bukan bukti listing aktif**. Registri lalu MEMPROBE:

- `uptime` dihitung dari probe berkala → 0% sampai beberapa putaran.
- `task_conformance` = HTTP **405** selama belum ada endpoint A2A JSON-RPC (`message/send`, `message/stream`).
  Kartu saja tidak cukup: siapkan rute JSON-RPC minimal (method `message/send`, balasan `task`/`message`),
  baru conformance bisa lulus.
- Registri berbasis ERC-8004 / sign-in (agenstry, 8004scan) butuh akun manusia — pisahkan sebagai langkah operator.

## 3. Halaman indeks publik (aset jualan, bukan hiasan)

Halaman yang mengukur PENJUAL LAIN dengan probe sendiri memberi dua hasil: trafik organik dan kredibilitas
("kami memeriksa, bukan mengklaim"). Resep yang terbukti:

1. Sumber sampel: snapshot Bazaar (`data/bazaar.jsonl`) → URL unik, **satu host satu baris**, buang host sendiri,
   acak dengan seed tetap supaya angkanya bisa direproduksi.
2. Probe `GET` tanpa bayar, timeout 7 s, 16 paralel; catat status, ms, `x402Version`, jumlah `accepts`, network,
   amount, ada-tidaknya header `PAYMENT-REQUIRED`.
3. Skor 0–100: reachable 20 · 402 25 · versi 10 · accepts[] 15 · header 15 · Base 5 · amount>0 5 · latency 5;
   grade A ≥90 / B ≥75 / C ≥60 / D ≥40 / F.
4. Terbitkan **`/trust.html` + `/api/v1/trust.json`** (JSON memuat method, timestamp, stats, seluruh baris) dan
   ulangi tiap 6 jam lewat loop `setsid` + saklar STOP.
5. Angka headline HARUS dari run probe itu (mis. "80/100 answered 402, median 249 ms, 28 grade A"), bukan ronde lama.

Verifikasi wajib sebelum melapor: halaman 200 + ukuran, JSON valid, 0 pageerror, 0 overflow horizontal di 1440 dan 390.
