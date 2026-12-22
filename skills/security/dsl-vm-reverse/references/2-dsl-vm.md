## 2. Ciri DSL VM

### Ciri kode

```javascript
// Ciri 1: IIFE, variabel satu huruf memetakan konstanta angka
!function () {
  var U = void 0, y = parseInt, E0 = Function, AN = Uint8Array;
  var E = 15, l = 10, m = 12, x = 16, S = 13, $ = 11;
  // konstanta angka dipetakan ke nama variabel pengganti angka asli
}();

// Ciri 2: loop interpreter DG()
function DG(C, d, /* ... */) {
  var d = []; // array meniru stack/lokal WASM
  for (d[7] = x; d[7] !== U; ) {
    var aE = d[7] & 31;        // 5 bit rendah = opcode
    var O = (d[7] >> 5) & 31;   // 5 bit berikutnya = sub-operasi
    switch (aE) {
      case 0: /* ... */ d[7] = 612; break;
      case 1: /* ... */
      // ... N case
    }
  }
}

// Ciri 3: tabel konstanta C[9] menyimpan indeks fungsi dan string
// C[9][0]   = ["pc"]     -> deskripsi parameter fungsi
// C[9][667] = "string"   -> konstanta string
// C[9][x]   = number     -> indeks fungsi

// Ciri 4: pola panggilan W(C[index], null, ...)
// W = Function.prototype.call.bind(call)
// semua fungsi bawaan dipanggil lewat indeks C[index]

// Ciri 5: format encoding instruksi
// d[7] = opcode (bit 0-4) | subop (bit 5-9) | operand (bit 10+)
```

### Format encoding opcode

Setiap instruksi dikodekan sebagai integer 32 bit:

```text
bit 0-4   : opcode (0-N)
bit 5-9   : sub-operation (0-31)
bit 10-31 : operand / immediate

Dekode:
  aE   = d[7] & 31         -> opcode
  O    = (d[7] >> 5) & 31  -> sub-operation
  operand = d[7] >> 10
```
