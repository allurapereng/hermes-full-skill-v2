// Pola siap salin untuk worker pemindai Node. Bukan program utuh — ambil bagiannya.

/* 1. POOL ANTREAN dengan daftar penunggu (bukan satu slot) ------------------
   Satu slot `bangun` yang ditimpa tiap pekerja = hanya satu yang bangun;
   dengan N pekerja laju jatuh ke ±1 target per timeout. */
const antre = [];
const tunggu = [];
const bangunkan = () => { while (tunggu.length && antre.length) tunggu.shift()(antre.shift()); };
const tutupAntre = () => { while (tunggu.length) tunggu.shift()(null); };

function ambil() {
  if (antre.length) return Promise.resolve(antre.shift());
  if (!buka) return Promise.resolve(null);
  return new Promise((r) => tunggu.push(r));
}

async function pekerja() {
  while (true) {
    const item = await ambil();
    if (!item) return;
    const hasil = await proses(item);
    selesai += 1;
    if (item.baris > watermark) watermark = item.baris;
    if (selesai % BATCH === 0) simpanProgress(watermark);   // watermark = baris yang benar-benar selesai
  }
}

const pekerjaan = Array.from({ length: CONC }, () => pekerja());
/* produsen: antre.push(item); bangunkan();  |  selesai baca: buka=false; tutupAntre() */

/* 2. FAN-OUT PARALEL dengan tenggat per TARGET + pembatalan ---------------
   Jangan: for (const p of PATHS) await probe(p)  // biaya = PATHS x timeout */
function periksa(target) {
  return new Promise((resolve) => {
    let beres = false;
    const bunuh = [];
    const jam = setTimeout(() => selesai({ found: false }), DEADLINE_TARGET);
    function selesai(h) {
      if (beres) return;
      beres = true;
      clearTimeout(jam);
      for (const b of bunuh) b();          // sisa probe dimusnahkan
      resolve(h);
    }
    let sisa = PATHS.length * PORTS.length;
    for (const port of PORTS) for (const jalur of PATHS) {
      probe(port, jalur, bunuh).then((h) => {
        if (h.found) selesai(h);
        else if (--sisa === 0) selesai({ found: false });
      });
    }
  });
}

// di dalam probe(): tenggat keras per probe, bukan hanya socket idle
function probe(port, jalur, bunuh) {
  return new Promise((resolve) => {
    let beres = false;
    const tutup = (h) => { if (!beres) { beres = true; clearTimeout(jam); req.destroy(); resolve(h); } };
    const req = klien(port).request({ /* ... */ }, (res) => { /* hitung bytes O(1), putuskan, tutup() */ });
    const jam = setTimeout(() => tutup({ found: false }), TIMEOUT_PROBE);
    req.on('error', () => tutup({ found: false }));
    req.end();
    bunuh.push(() => req.destroy());
  });
}

/* 3. DEDUPE INTERVAL sebelum ekspansi ------------------------------------
   Masukan bertumpuk = target yang sama discan berkali-kali. */
const interval = baris.map(parse).filter(Boolean).sort((a, b) => a.start - b.start);
const gabung = [];
for (const cur of interval) {
  const last = gabung[gabung.length - 1];
  if (last && cur.start <= last.end + 1) { if (cur.end > last.end) last.end = cur.end; continue; }
  gabung.push({ ...cur });
}

/* 4. KELUAR TEGAS setelah flush ------------------------------------------ */
await tutupStream(out);
console.log('[+] Selesai');
setTimeout(() => process.exit(0), 150).unref();
