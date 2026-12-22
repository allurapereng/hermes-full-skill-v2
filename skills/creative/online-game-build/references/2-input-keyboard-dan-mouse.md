## 2. Input: keyboard DAN mouse

- Keyboard untuk gerak (`WASD`/panah), aksi (`Space`), dan **Enter** untuk mulai/ulang.
- Mouse untuk menembak/memilih: `pointerdown` di kanvas, koordinat dinormalkan
  ke ruang dunia (`(e.offsetX / kanvas.clientWidth) * lebarDunia`).
- Selalu `e.preventDefault()` pada tombol yang menggulir halaman (Space, panah).
- Simpan keadaan tombol di objek `tombol = {}` dan baca di `simulasi()`, **bukan**
  langsung mengubah posisi di handler (kalau tidak, gerak tergantung fps).
- Fokus: klik kanvas sekali sebelum membaca tombol (browser tidak mengirim
  keydown ke halaman yang belum fokus).

