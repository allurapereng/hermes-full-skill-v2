---
name: audio-dsp-production
description: "Use when synthesising and mastering audio in pure Python."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Audio DSP production (numpy/scipy, no plugins, no AI music model)

Produce, mix and master a real track from Python: every sound is code, every claim is a
measurement. Verified end-to-end on the Taskmarket bounty `TSK-1NKTJC8W` (130 BPM
guaracha remix, 112 bars, -9.8 LUFS / -1.0 dBTP, 0 clipped samples).

## When to Use

- A brief asks for a song, remix, stem, loop, jingle or any audio deliverable and no DAW or
  music model is available (or one is not allowed).
- A provided reference/baseline must be measured (tempo, key, loudness) and used inside a new track.
- A track must hit a loudness/true-peak target (e.g. "around -9 LUFS, no clipping") with proof.
- You need to verify audio claims with tools rather than by ear.
- Bukan untuk: menulis lagu/lirik atau memilih gaya genre (itu pekerjaan kreatif terpisah);
  memakai plugin DAW berlisensi atau model AI music (skill ini murni kode + numpy/scipy);
  sekadar konversi format tanpa produksi (cukup `ffmpeg -i in.wav out.mp3`).

## Pipeline

1. **Measure the reference first** (if a reference/baseline is given): `ffprobe` for format,
   `ffmpeg -af ebur128=peak=true` for LUFS/true peak, a kick detector for grid offset + median
   inter-onset interval -> BPM, chroma + Krumhansl-Schmuckler for key. Write the numbers down;
   they decide the grid, the key and the mix target.
2. **Write the instrument library** (`lib_synth.py`): oscillators (additive band-limited saw/square),
   additive plucked string, FM/additive bell, formant vowel, drums (kick/snare/clap/maraca/hat/
   tambor), filters (`scipy.signal.sosfilt`), saturation, IR reverb (`fftconvolve`), ping-pong delay
   (`lfilter` with a sparse `a`), sidechain gain, compressor, limiter (see references).
3. **Arrange** (`make_song.py`): section list in bars, pattern tables in 16ths, one bus for
   drums/percussion and one for music (the music bus is ducked by the kick). Peak-normalise to
   -3 dBFS and dump `mix_raw.wav` so mastering can be re-run without re-rendering.
4. **Master** (`master.py`): glue compressor -> peak normalise -> look-ahead limiter ->
   4x oversampled soft-clip true-peak ceiling; iterate gain to the LUFS target and the clip
   ceiling down until the measured true peak is at the target.
5. **Verify independently** (`verify.py`): tempo comb over the master, section RMS, LUFS + true
   peak via `ffmpeg ebur128`, clipped-sample count, stereo correlation, correlation of any
   reference material actually layered into the mix.
6. **Visual QA**: render waveform + log-frequency spectrogram (PIL) and look at it; it catches
   arrangement flatness and a strip that is not really quiet.

## Alur kerja

1. Tulis angka referensi ke `produce/MEASUREMENTS.md` (dari JSON mentah, bukan diketik ulang).
2. Bangun `lib_synth.py` dan uji satu instrumen per suara (render pendek, cek peak).
3. Susun lagu per bar; simpan `mix_raw.wav` agar mastering bisa diulang cepat.
4. Master sampai target LUFS/dBTP; catat gain dan reduksi limiter tiap iterasi.
5. Verifikasi dengan `verify.py` + `ffmpeg ebur128`; bandingkan dua pengukuran.
6. Render spektrogram/waveform dan periksa gambar; baru klaim selesai.

## Perintah nyata

```bash
# 1. referensi: format, durasi, loudness/true peak
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels:format=duration -of json ref.wav
ffmpeg -hide_banner -nostats -i ref.wav -af ebur128=peak=true -f null - 2>&1 | tail -14

# 2. render & master
python3 produce/make_song.py --out out/mix_raw.wav
python3 produce/master.py --in out/mix_raw.wav --out out/master.wav --lufs -9.8

# 3. ukur hasil (angka harus dari alat, bukan dari telinga)
ffmpeg -hide_banner -nostats -i out/master.wav -af ebur128=peak=true -f null - 2>&1 | \
  grep -E "I:|Peak:"
python3 -c "import wave,numpy as np; w=wave.open('out/master.wav'); x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')/32768; print('peak',abs(x).max(),'clipped',int((abs(x)>=0.999).sum()))"

# 4. encode dan ukur ulang (MP3 menaikkan true peak ~0.2 dB)
ffmpeg -y -hide_banner -loglevel error -i out/master.wav -codec:a libmp3lame -b:a 320k out/master.mp3
ffmpeg -hide_banner -nostats -i out/master.mp3 -af ebur128=peak=true -f null - 2>&1 | tail -6

# 5. alat tersedia?
python3 -c "import numpy,scipy; print(numpy.__version__, scipy.__version__)"
```

## Hard rules learned the hard way

- **BS.1770 loudness: SUM the channel mean-squares, never average them.** Averaging reads 3.0 LU low for stereo material and silently makes every target impossible to hit.
- **`tanh` is not a clipper.** `tanh(x/ceil)*ceil` gives `0.76*ceil` at the ceiling: it attenuates everything by ~3 dB instead of acting only near the ceiling. Use a piecewise cubic that is linear below half the ceiling and saturates at 1.5x.
- **Never oversample a whole 3-minute file with FFT zero-padding** (minutes of CPU, hundreds of MB). Use `scipy.signal.upfirdn` with a windowed-sinc (2 s for the whole track) or block-wise processing.
- **Never write a Python loop over the sample array** for limiters/envelopes. Sliding max/min via sparse-table doubling + `fftconvolve` smoothing runs in ~2 s for 9 M samples; a `for i in range(n)` loop takes minutes per pass and stalls the iteration loop.
- **Loudness targets are won at the source, not in the limiter.** If the LUFS stalls while the limiter reduction climbs past ~4 dB, lower the crest factor instead: soften the kick click, saturate the drum bus, reduce the sidechain depth. That alone moved the same mix from -11.6 LUFS at -13.9 dB of limiting to -9.8 LUFS at -2.7 dB.
- **Match the reference's octave-band power tilt** (10log10 band power relative to the lowest band) with one presence bell + one high-shelf; iterate a small grid search until every band is within ~2 dB. It is the cheapest way to sound like the genre you were handed.
- **Master to -1.0 dBTP so the MP3 lands at ~-0.8 dBFS**: MP3 encoding adds ~0.2 dB of true peak. Always re-measure the encoded file, not only the WAV.
- **Verification numbers must come from a tool you can name** (`ffmpeg ebur128`, `ffprobe`, own detector) and be cross-checked: own LUFS vs ffmpeg agreed within 0.2 LU after the fix above.
- **Alignment when layering a supplied loop**: find the loop's first kick (it is rarely at t=0; here 0.042 s), trim the file by that offset before placing it on your own bar grid, then prove it with the zero-lag correlation of the isolated layer (should be 1.000000) and the beat/half-beat low-band contrast.
- Keep a `produce/` folder with the exact scripts and a MEASUREMENTS.md generated from the raw JSON outputs (never re-typed by hand) so every number in the write-up is traceable.

## Jebakan operasional

- **`ffmpeg -af ebur128` menulis ke stderr, bukan stdout.** Selalu `2>&1` atau `-f null -` + redirect;
  grep `I:` untuk integrated LUFS dan `Peak:` untuk true peak.
- **Sampel ter-clip di PCM 16-bit tidak terlihat sebagai >1.0.** Konversi ke float dengan `/32768`
  sebelum menghitung; nilai `>= 0.999` mendekati clip.
- **`scipy`/`numpy` harus ada sebelum mulai.** Mesin ini punya numpy 2.5.5 + scipy 1.18.1, tetapi
  `soundfile` TIDAK terpasang — baca/tulis WAV lewat modul `wave` bawaan atau `scipy.io.wavfile`.
- **Render ulang dari `mix_raw.wav`, bukan dari master.** Mastering ulang yang mengubah gain tidak
  boleh memaksa render sintesis ulang (mahal dan bisa mengubah seed).
- **Jangan percaya LUFS satu alat.** Bandingkan implementasi sendiri dengan ffmpeg; selisih >0.2 LU
  tanda bug BS.1770 (biasanya rata-rata antar channel).
- **Klaim "-1 dBTP" harus diukur setelah encode** dan pada file yang dikirim, bukan hanya WAV.

## References

- `references/dsp-recipes.md` - copy-ready implementations: LUFS (BS.1770-4), vectorised look-ahead
  limiter, polyphase soft-clip true-peak ceiling, compressor, octave-band tilt, tempo comb.

## Sumber

- https://ffmpeg.org/ffmpeg-filters.html#ebur128
- https://www.itu.int/rec/R-REC-BS.1770
- https://docs.scipy.org/doc/scipy/reference/signal.html
- https://ffmpeg.org/ffmpeg-codecs.html

## Verifikasi

- `ffmpeg ... ebur128=peak=true` harus menunjukkan I dalam ±0.2 LU dari target dan Peak ≤ target
  (mis. -1.0 dBTP), diukur ulang pada MP3 juga.
- Hitung sampel clip dari buffer float: harus 0; uji dengan file sengaja di-clip → hitungan harus
  >0 (gerbang tidak boleh buta).
- Jalankan `verify.py` dan `ffmpeg` 2×; angka LUFS/true peak harus stabil.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
