---
name: leiloeiro-juridico
description: 'Use when analyzing Brazilian judicial auction law risk.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [leilao, brasil, cpc, direito-imobiliario, arrematacao, nulidade]
triggers: ["juridico leilao", "nulidade leilao", "bem de familia leilao", "alienacao fiduciaria leilao", "cpc 829", "fraude execucao"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Leiloeiro Jurídico — risco jurídico de leilão (Brasil)

Análise de leilão judicial (CPC/2015, arts. 829–903) e extrajudicial (Lei 9.514/97) dengan foco em
nulidade da hasta, bem de família (Lei 8.009/90), ônus reais, fraude à execução (art. 792) e
regularização fundiária (Lei 13.465/2017).

## When to use

- Piercing/árbitro analisa imóvel de leilão: nulidade da hasta, bem de família, alienação fiduciária, CPC 829.
- Due diligence de matrícula: titularidade, ônus/gravames, histórico de proprietários, APP/faixa de marinha.
- Fraude à execução, adjudicação compulsória, ITBI/ganho de capital na revenda, penhora online.
- Checagem de intimação do cônjuge/companheiro na penhora de imóvel (art. 842 CPC; exceção separação absoluta).

- Bukan untuk: parecer jurídico definitivo ou representação processual (é análise documental/apoio);
  leilão fora do Brasil; cálculo de arrematação/leiloeiro pipeline (`leiloeiro-ia`, `junta-leiloeiros`);
  consulta a processo sigiloso sem autorização.

## Pontos de nulidade e exceções (conferir sempre)

1. **Nulidade relativa** por falta de intimação do cônjuge (STJ): não é automática — depende de prejuízo.
   Checar nos autos se consta intimação do cônjuge/companheiro.
2. **Bem de família (Lei 8.009/90)**: imune à execução, salvo exceções legais — financiamento SFH/alienação
   fiduciária do próprio imóvel, tributos do imóvel, execução de hipoteca (art. 3º V, conforme
   jurisprudência), aquisição criminosa, pensão alimentícia. **Fiança locatícia** é controversa (Súmula 549 STJ).
3. **Revogado**: exceção sobre trabalhador doméstico (LC 150/2015) — não aplicar como vigente.
4. **CPC art. 829**: prazo de 5 dias para pagamento; art. 842: intimação do cônjuge na penhora.
5. **Fraude à execução (art. 792)**: averbar no registro; ônus da prova do terceiro adquirente de boa-fé.
6. **Hipoteca**: não há regra temporal genérica; aplicar art. 3º V e jurisprudência.
7. **Matrícula**: identificação (número, área, confrontações), titularidade atual, ônus/gravames,
   histórico de proprietários para rastrear vício de origem, APP/faixa de marinha (laudêmio).

## Fluxo de trabalho

1. Delimitar tipo de leilão (judicial vs extrajudicial) e o que se quer provar (nulidade, arrematação, risco do arrematante).
2. Ler matrícula: ônus, gravames, ações reais, indisponibilidades.
3. Ler o processo: intimação do cônjuge, publicação de edital, avaliação, prazo art. 829, penhora.
4. Checar hipóteses excepcionais (bem de família, fraude, APP/marinha, tributário propter rem).
5. Classificar cada achado como fundamento forte / controvertido / descartado; citar artigo e súmula.
6. Registrar revisão e usar `scripts/governance.py` (advisory) bila perlu catatan lokal.

## Perintah nyata

```bash
cd /root/.hermes/skills/software-development/leiloeiro-juridico
python3 - <<'PY'
import sys; sys.path.insert(0, 'scripts')
import governance
print('rate ok:', governance.check_rate('query'))
print('recent:', governance.get_recent_actions(5))
PY
```

```bash
# catatan lokal opsional (direktori absolut privat, tanpa symlink)
export LEILOEIRO_JURIDICO_STATE_DIR="$HOME/.leiloeiro-juridico"
python3 - <<'PY'
import sys, os; sys.path.insert(0, 'scripts')
import governance
print(governance.log_action('revisao-matricula', {'imovel': 'exemplo'}))
PY
```

## Jebakan

- **Bem de família não é exceção trabalhista doméstica** — inciso revogado pela LC 150/2015.
- **Nulidade não é automática**: falta de intimação do cônjuge exige prejuízo (nulidade relativa).
- **Hipoteca não tem regra temporal genérica** — não inventar prazo.
- **Fiança locatícia**: Súmula 549 STJ controversa; marcar como tese, não certeza.
- `governance.py` hanya pembukuan advisory; tanpa `LEILOEIRO_JURIDICO_STATE_DIR` ia tidak menulis log;
  symlink atau direktori publik ditolak.
- Jangan menyimpulkan "nulo" dari satu dokumen; butuh matrícula + autos.
- ITBI: base de cálculo discutida (Tema 1.113 STJ) — jangan salin angka tanpa fonte.
- Jangan memakai jawaban ini sebagai nasihat hukum final; sebutkan batas dokumen yang diperiksa.

## Verifikasi

- `python3 -c "import sys; sys.path.insert(0,'scripts'); import governance; print(governance.check_rate())"` → exit 0.
- `log_action` lalu `get_recent_actions` mengembalikan entri yang sama; jalankan 2×, cek idempoten.
- Uji negatif: `LEILOEIRO_JURIDICO_STATE_DIR=relative/path` harus ValueError.
- Setiap klaim nullity punya sitasi artikel/súmula; tandai yang "controverso".

## Sumber

- https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13105.htm
- https://www.planalto.gov.br/ccivil_03/leis/l9514.htm
- https://www.planalto.gov.br/ccivil_03/leis/l8009.htm
- https://scon.stj.jus.br/SCON/
