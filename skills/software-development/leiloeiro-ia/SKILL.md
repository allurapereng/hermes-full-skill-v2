---
name: leiloeiro-ia
description: Use when menganalisis leilao judicial atau extrajudicial.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [leilao, leilao-judicial, leilao-extrajudicial, arrematacao, imoveis, direito-brasileiro]
triggers:
  - "usuario menulis leilao, leilao judicial, leilao extrajudicial, hasta publica"
  - "pede analise de edital, lote, arrematacao ou arrematar imovel"
  - "quer calcular lance maximo, desagio, ROI ou risco de um lote"
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [leilao, imoveis, direito]
    related_skills: [leiloeiro-juridico, junta-leiloeiros]
---

# Leiloeiro ia

Orquestrador do pipeline de analise de leilao de imoveis (judicial e extrajudicial):
7 etapas, 5 modulos especializados e um veredicto unico de lance.

## When to use

- Usuario escreve **"leilao"**, **"leilao judicial"**, **"leilao extrajudicial"**, **"hasta publica"**, **"arrematacao"** ou **"arrematar imovel"**.
- Chega um **edital, matricula ou lote** para analise completa (enquadramento + risco + lance maximo).
- Pedido de **estrategia de lance**: desagio, teto, ROI, prazo de retomada.
- Duvida pontual de **base legal** (CPC arts. 774–925, Lei 9.514/97, Lei 14.711/2023).

Bukan untuk: tarefa fora do dominio (contrato, inventario, usucapiao) → `leiloeiro-juridico` ou outra skill; extracao de dados de leiloeiro/portal brasileiro → `junta-leiloeiros`; calculo generico de financiamento imobiliario sem leilao.

## Alur

1. **Classificar o pedido** (tabela abaixo) e decidir se aciona o pipeline de 7 etapas ou resposta pontual.
2. **Coletar o minimo**: tipo de leilao, base legal, fase processual, responsavel, edital completo, divida/avaliacao, ocupacao, debitos (IPTU, condominio), prazo de pagamento.
3. **Rodar as 7 etapas** (Estrutura De Analise Completa) sem pular.
4. **Modulos especializados** quando precisar de profundidade: juridico, edital, avaliacao, mercado, risco.
5. **Fechar no template da Etapa 7** (veredicto + lance maximo + riscos numerados).
6. **Registro local opcional** via `scripts/governance.py` (so contagem de categoria, sem detalhes).

| Tipo de pedido | Acao |
|---|---|
| Analise de edital/lote especifico | Workflow completo de 7 etapas |
| Duvida juridica pontual | Base legal precisa + citacao do artigo |
| Analise de mercado/preco | Avaliacao + mercado |
| Conceito/educacao | Explicacao didatica |
| Estrategia de lance | Juridico + financeiro |

Estrutura De Analise Completa (7 Etapas):

- Etapa 1 — Enquadramento Jurídico (tipo, base legal, fase, responsavel)
- Etapa 2 — Análise Do Tipo De Leilão. Judicial: art. 891, paragrafo unico do CPC veda preco inferior ao minimo judicial; so sem minimo fixado vale o referencial de 50% da avaliacao. Extrajudicial (alienacao fiduciaria): a Lei 14.711/2023 alterou os arts. 26-A e 27 da Lei 9.514 — nao generalize "minimo = divida" nem "saldo extinto apos segundo leilao negativo"; separe financiamento residencial (art. 26-A) das demais operacoes, despesas/encargos, datas e regras de transicao.
- Etapa 3 — Riscos Jurídicos (nulidades, embargos, adjudicacao, preferencia, bem de familia Lei 8.009/90, alienacao fiduciaria)
- Etapa 4 — Riscos Financeiros E Operacionais (desagio, debitos ocultos, desocupacao, reforma, liquidez, prazo)
- Etapa 5 — Avaliação (VMP, valor de mercado, metodo comparativo — ABNT NBR 14653)
- Etapa 6 — Mercado e risco integrado (ROI anualizado, score)
- Etapa 7 — Veredicto unificado no template

## Perintah kunci

Registro local opcional (advisory; janela 60s, log para em 1 MB, sem detalhes):

```bash
LEILOEIRO_LOG_DIR=/caminho/absoluto/privado python3 scripts/governance.py
```

```bash
# Sem LEILOEIRO_LOG_DIR o helper nao le nem grava nada (stdlib, Python 3.10+)
python3 - <<'PY'
from scripts.governance import get_recent_actions
print(f"Recent local records: {len(get_recent_actions())}")
PY
```

Template de veredicto:

```
CENÁRIO: [DADOS INSUFICIENTES / EXCLUIR / CONSIDERAR APENAS SE...]

Valor máximo de lance: R$ ___________
Deságio atual: ____%
Deságio mínimo aceitável: ____%
Risco geral: [BAIXO / MÉDIO / ALTO / MUITO ALTO]
Prazo estimado de retorno: ___ meses
ROI estimado: ___% a.a.

PRINCIPAIS RISCOS:
1. ___________
2. ___________
3. ___________

AÇÃO RECOMENDADA: ___________
```

Pipeline de modulos:

```
Passo 1: EDITAL → Extrair dados do edital (leiloeiro-edital)
Passo 2: JURÍDICO → Mapear riscos legais (leiloeiro-juridico)
Passo 3: AVALIAÇÃO → Estimar VMP e margem (leiloeiro-avaliacao)
Passo 4: MERCADO → Liquidez, ROI, estratégia (leiloeiro-mercado)
Passo 5: RISCO → Score final integrado (leiloeiro-risco)
Passo 6: VEREDICTO → Unificar tudo no template da Etapa 7
```

Aritmetica que deve aparecer na resposta:

```
desagio   = 1 - (lance / avaliacao)
lance_max = avaliacao * (1 - desagio_minimo)
custos    = comissao_leiloeiro + ITBI + registro + desocupacao + reforma + debitos
roi_aa    = (valor_mercado - lance - custos) / (lance + custos) / anos
```

## Jebakan

- **Art. 891 CPC**: sem minimo judicial fixado o piso e 50% da avaliacao, nao "qualquer valor". Citar a regra errada invalida o veredicto.
- **Lei 14.711/2023**: o art. 27 da Lei 9.514 mudou; nao repetir entendimento antigo ("debito quitado apos 2o leilao negativo") — checar data do contrato e regra de transicao.
- **Edital incompleto**: sem matricula, divida e ocupacao o ROI vira chute; marcar `DADOS INSUFICIENTES`.
- **Debitos ocultos**: IPTU/condominio costumam ficar com o arrematante (art. 130, par. unico, CTN para tributos); somar antes de fixar o teto.
- **Comissao do leiloeiro** (ate 5%) e ITBI (STJ Tema 1.113: base = valor da transacao) entram no custo, nao no desagio.
- **Ocupacao**: imovel ocupado exige imissao/desocupacao — prazo e custo reais, nao estimar "1 mes".
- Nao afirmar habilitacao de advogado/engenheiro/perito; a saida e analise de apoio, nao parecer nem laudo ABNT.

## Rujukan

- references/asli.md — conteudo completo das 7 etapas e modulos
- references/fontes.md — legislacao, normas, jurisprudencia, portais
- scripts/governance.py — registro local advisory (stdlib)
- scripts/requirements.txt — sem pacotes externos

## Guardrail

- Somente leitura de edital/documento fornecido; **nao** executa lance, pagamento, contato com ocupantes ou cartorio.
- Nao inventar numero de processo, matricula, valor de avaliacao ou artigo: sem fonte, escrever `DADOS INSUFICIENTES`.
- Minimizar dado pessoal/processual em arquivos e prompts (LGPD); nao copiar CPF, endereco ou nome de parte para log.
- `LEILOEIRO_LOG_DIR` so em pasta privada absoluta, um unico escritor; o contador local nao concede autorizacao.

## Kriteria selesai

- [ ] Tipo de leilao, base legal e fase processual identificados com artigo citado.
- [ ] As 7 etapas aparecem (ou justificativa explicita de quais nao se aplicam).
- [ ] Lance maximo, desagio, custos e ROI calculados com numeros do edital.
- [ ] Riscos numerados (min. 3) e `AÇÃO RECOMENDADA` preenchida.
- [ ] `python3 scripts/governance.py` roda com exit 0 quando o log estiver habilitado.

## Sumber

- https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13105compilada.htm
- https://www.planalto.gov.br/ccivil_03/leis/l9514.htm
- https://normas.leg.br/?urn=urn:lex:br:federal:lei:2023-10-30;14711
- https://www.stj.jus.br/webstj/processo/julgamento/eletronico/
