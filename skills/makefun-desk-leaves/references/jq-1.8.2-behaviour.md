# jq 1.8.2 — perilaku yang terukur (dipakai untuk leaf spec-jq)

Biner pembanding (jq sistem bisa 1.6 dan BEDA):

```bash
curl -sSL -o /tmp/jq182 https://github.com/jqlang/jq/releases/download/jq-1.8.2/jq-linux-amd64
chmod +x /tmp/jq182 && /tmp/jq182 --version        # jq-1.8.2
```

Jangan pakai `/usr/bin/jq` sebagai referensi tanpa memeriksa versinya: pada 1.6 `"ab" * 0` = `null`, pada 1.8.2 = `""`.

## Operator `*` `/` `%` (leaf multiplicative)

```
3 * 4            -> 12            2.5 * 2 -> 5
"ab" * 3         -> "ababab"      "ab" * 2.9 -> "abab"   (jumlah ulangan di-trunc)
"ab" * 0         -> ""             "ab" * -1  -> null     (nol = string kosong, negatif = null)
2 * "ab"         -> "abab"         (operand berkomutatif — number * string juga mengulang)
2 * 1e308        -> 1.7976931348623157e+308   (overflow DI-CLAMP, bukan Infinity)
{"a":{"b":1}} * {"a":{"c":2}} -> {"a":{"b":1,"c":2}}      deep merge; nilai non-objek di kanan MENGGANTI
7 / 2            -> 3.5            1 / 0 -> error "number (1) and number (0) cannot be divided because the divisor is zero"
"a, b" / ", "    -> ["a","b"]     "abc" / "" -> ["a","b","c"]
5 % 3            -> 2              (-5) % 3 -> -2        (kedua operand di-trunc ke integer)
5.5 % 2          -> 1              5 % 0.5  -> error (remainder) karena pembagi ter-trunc jadi nol
"ab" * 10000000000 -> error "Repeat string result too long"      (batas hasil 1<<28 karakter)
```

## `add`, `any`, `all`

```
add              reduce .[] as $x (null; . + $x)  -> [] = null, {} = null, [1,2,3] = 6, {"a":1,"b":2} = 3
add(f)           reduce f as $x (null; . + $x); add(empty) = null
any / all        any = any(.[]; .)  ·  [] | any = false · [] | all = true · short-circuit
any(c) / all(c)  kondisi atas .[];  any(g; c) / all(g; c) = generator lalu kondisi atas keluarannya
non-iterable     null | any -> error "Cannot iterate over null (null)" (SEBELUM kondisi dijalankan)
```

## `range`

```
range(3) -> 0 1 2 · range(2.5) -> 0 1 2 · range(-2) -> kosong
range(1;4) -> 1 2 3 · range(3;0) -> kosong · range(0;10;3) -> 0 3 6 9 · range(5;0;-2) -> 5 3 1
range(0;1;0) -> kosong (step 0, bukan tak berujung) · range(0;3;-1) -> kosong (arah salah)
range(empty) -> kosong · range(1,2) -> 0 0 1 (argumen multi-nilai: walk dijalankan per nilai)
range("a") / range(null) -> error "Range bounds must be numeric"
```

## Matematika: SEMUA arity 0 (input, bukan argumen)

exp exp2 exp10 expm1 log log2 log10 log1p sin cos tan asin acos atan sinh cosh tanh asinh acosh atanh

```
1|exp -> 2.718281828459045 · 3|exp2 -> 8 · 2|exp10 -> 100
1|log -> 0 · 0|log -> -1.7976931348623157e+308 (clamp -MAX, bukan -Infinity) · -1|log -> null
2|asin -> null · 0|acosh -> null · 2|atanh -> null          (NaN -> null)
"a"|exp -> error "string ("a") number required"
```

## Pola uji differensial yang bekerja

1. Kirim matriks kasus sebagai **JSON** ke node (bukan literal Python): `true/false/null` di list Python memicu
   `NameError`; tulis kasus ke file `.json` lalu `json.load`.
2. Node mengembalikan `[{ok:[...jq(f,v)]}]` atau `[{err:e.value}]` — satu objek per kasus, urutannya sama.
3. jq dijalankan per kasus (`/tmp/jq182 -c "<filter>"`, input JSON), output multi-baris di-`json.loads` per baris.
4. Bandingkan **array keluaran** dengan array keluaran. Jangan membandingkan `JSON.stringify([...jq()])` dengan satu
   baris stdout jq: filter yang menghasilkan satu nilai akan terlihat "beda" 100% (artefak `[null]` vs `null`).
5. Untuk pesan error, bandingkan teks setelah `): ` dan buang sufiks lokasi (` (at <stdin>:1)`).

Kasus yang wajib ada: nilai kosong (`[]`, `{}`, `empty`), angka ekstrem (`0`, `-0.0`, `1e308`, `1e-320`), tipe salah
(`null`, `true`, `"a"`, `[1]`, `{}`), argumen filter multi-output, dan short-circuit (error setelah hasil pertama
TIDAK boleh muncul).
