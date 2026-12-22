### SKOR (jaminan ulang, 3 framework)
{'framework': 'pydantic-ai', 'install_s': 0.4, 'site_mb': 96.1, 'smoke_ok': True, 'smoke_s': 1.2, 'license': 'MIT'}
{'framework': 'smolagents', 'install_s': 0.3, 'site_mb': 118.4, 'smoke_ok': True, 'smoke_s': 0.8, 'license': 'Apache-2.0'}
{'framework': 'agno', 'install_s': 0.4, 'site_mb': 138.6, 'smoke_ok': True, 'smoke_s': 1.0, 'license': 'Apache-2.0'}

### KONTROL NEGATIF — endpoint mati :8844
    raise map_connection_error(e, model_name) from e
pydantic_ai.exceptions.ModelConnectionError: Connection error.

### PIP VERSI TERPASANG
venv-pydantic-ai: Version: 2.83.0
venv-smolagents: Version: 1.26.1
venv-agno: Version: 3.3.5

### PUTARAN 1 (keluaran mentah, dipotong)
pydantic-ai -> smoke_ok True | ['FINAL: hasil=42 selesai', 'TOOL_CALLS: 2']
smolagents -> smoke_ok True | ['FINAL: hasil=42 selesai', "STAT: {'requests': 16, 'tool_choice_seen': 16, 'tool_result_42': True}"]
agno -> smoke_ok True | ['FINAL: hasil=42 selesai']
