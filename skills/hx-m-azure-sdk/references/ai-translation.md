# Translator — teks real-time & terjemahan dokumen batch (py)

Dua paket berbeda: `azure-ai-translation-text` (real-time) dan `azure-ai-translation-document`
(batch, butuh Blob + SAS). Jangan tertukar.

## Teks

```bash
pip install azure-ai-translation-text
```
```python
import os
from azure.ai.translation.text import TextTranslationClient
from azure.core.credentials import AzureKeyCredential

client = TextTranslationClient(credential=AzureKeyCredential(os.environ["AZURE_TRANSLATOR_KEY"]),
                               region=os.environ["AZURE_TRANSLATOR_REGION"])   # region WAJIB utk kunci
# Endpoint kustom: TextTranslationClient(credential=..., endpoint=os.environ["AZURE_TRANSLATOR_ENDPOINT"])
# Entra ID (disarankan): credential=DefaultAzureCredential() + endpoint
```

Operasi: `translate(body=[...], to=["es"], from_parameter="fr", text_type="html",
profanity_action="Marked", include_alignment=True)`, `transliterate(language="ja",
from_script="Latn", to_script="Jpan")`, `lookup_dictionary_entries`, `lookup_dictionary_examples`
(`DictionaryExampleTextItem`), `get_supported_languages()` (cache — jarang berubah),
`find_sentence_boundaries(language="en")`.

```python
r = client.translate(body=["Hello"], to=["es"])
for item in r:
    for t in item.translations: print(t.to, t.text)
    # deteksi bahasa: item.detected_language.language / .score
```

- Batch sampai **100** teks per permintaan; sebut bahasa sumber bila diketahui (akurasi).
- `text_type="html"` untuk konten HTML; `profanity_action` = `NoAction|Deleted|Marked`.
- Klien async untuk throughput tinggi.

## Dokumen (batch, format terjaga)

```bash
pip install azure-ai-translation-document
```
```python
from azure.ai.translation.document import (DocumentTranslationClient, DocumentTranslationInput,
                                           TranslationTarget, SingleDocumentTranslationClient)
client = DocumentTranslationClient(os.environ["AZURE_DOCUMENT_TRANSLATION_ENDPOINT"],
                                  AzureKeyCredential(os.environ["AZURE_DOCUMENT_TRANSLATION_KEY"]))
# Entra ID: DocumentTranslationClient(endpoint, DefaultAzureCredential())

poller = client.begin_translation(inputs=[DocumentTranslationInput(
    source_url=os.environ["AZURE_SOURCE_CONTAINER_URL"],
    targets=[TranslationTarget(target_url=os.environ["AZURE_TARGET_CONTAINER_URL"], language="es")])])
print(poller.status(), poller.details.documents_succeeded_count,
      poller.details.documents_failed_count)
```

- Kontainer sumber & target **wajib** Azure Blob Storage. SAS minimal: sumber `Read,List`;
  target `Write,List`. Jangan cetak URL SAS ke log.
- Satu target per bahasa; kontainer target terpisah per bahasa.
- `poller.status()` untuk operasi panjang; iterasi `list_document_statuses()` untuk kegagalan
  **per dokumen** — job sukses belum berarti semua dokumen sukses.
- `cancel_translation` untuk batal; `get_supported_document_formats()` / `get_supported_languages()`
  sebelum mengirim. Glosarium `TranslationGlossary` untuk istilah domain.
- Satu dokumen: `SingleDocumentTranslationClient.translate(body=bytes, target_language="es",
  content_type="application/vnd...wordprocessingml.document")`.
- Klien async untuk banyak job bersamaan; cek format didukung lebih dulu.
