# Provenance

Sumber (semua HTTP 200, diambil 2026-12-19T22:39Z, snapshot HTML + sha256 di
`~/.hermes/staging/skillforge/evidence/`):

| URL verbatim | snapshot | sha256 |
|---|---|---|
| https://github.com/pydantic/pydantic-ai | github-com-pydantic-pydantic-ai.html | 4d69161434df39efce30ad07fb34185cec6f73c2a7a41868ed8e4460fd7cbdb1 |
| https://github.com/huggingface/smolagents | github-com-huggingface-smolagents.html | d3bccf03d610404977dc325e13068c9dcdd98f2092ff00b8716e2df26dc0d3f6 |
| https://github.com/agno-agi/agno | github-com-agno-agi-agno.html | 20507163fd6c0ee229a57c56e7f298c3a5370bd94b8e6ea42da30a8b14af924d |

Kandidat grup H lain yang diperiksa tetapi tidak diskor (lihat `cards-dfh/cards.json`): crewAI-examples
(NO-LICENSE), autogen (CC-BY-4.0), langchain (MIT), smith hub (bukan repo), OpenHands/aider/cline/Roo/continue
(produk aplikasi, bukan pustaka untuk diimpor).

Lisensi: pydantic-ai MIT · smolagents Apache-2.0 · agno Apache-2.0 (dari `api.github.com/repos/*/license`,
dicatat `cards-dfh/license-H.json`). Lisensi berkas skill ini: MIT.

Yang diubah: README ketiga repo diringkas menjadi 6 dimensi skor; contoh "hello world" masing-masing
diganti versi yang mengarah ke stub lokal (`base_url`/`api_base`), ditambah assertion pada `/stat`.
Tidak ada kunci API yang disalin; token stub hanya `OPENAI_API_KEY=stub`.

Versi diuji: pydantic-ai-slim 2.83.0, smolagents 1.26.1, agno 3.3.5, Python 3.14.9, 2026-12-19.
Batas klaim: skor ini mengukur kelayakan pasang + tool-call dasar, bukan mutu output model.
