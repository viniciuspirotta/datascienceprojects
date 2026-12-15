# Portfólio de dados · Vinicius P. de Souza

[![testes](https://github.com/viniciuspirotta/datascienceprojects/actions/workflows/testes.yml/badge.svg)](https://github.com/viniciuspirotta/datascienceprojects/actions/workflows/testes.yml)

Analista de integrações em transição para análise e ciência de dados. Seis anos em suporte e integrações de sistemas de cobrança; hoje estudo Ciência de Dados na Univesp e concluo a certificação IBM Data Science (Coursera).

Gosto de perguntas ligadas à vida das pessoas: dívida, saúde, atendimento.

![Inadimplência das famílias e Selic com 6 meses de defasagem](projetos/01-inadimplencia-familias/figuras/02_selic_defasada.png)

*Do projeto 01: quando a Selic sobe, a inadimplência das famílias vai atrás uns 6 meses depois.*

## Projetos

| Projeto | Pergunta | Achado | Ferramentas |
|---|---|---|---|
| [A dívida que chega 6 meses depois](projetos/01-inadimplencia-familias) | A inadimplência das famílias está no pior momento da década? | 6,13% em out/2026, o maior desde 2015; segue a Selic com ~6 meses de atraso (r = 0,78) | pandas, matplotlib, API do Banco Central |
| [Desertos de saúde em SP](projetos/02-desertos-saude-sp) | Onde há mais gente por Unidade Básica de Saúde? | em andamento | pandas, geopandas, IBGE, CNES |
| [Triagem automática de chamados](projetos/03-triagem-chamados) | Dá para mandar cada chamado à fila certa só pelo texto? | 85% de acerto contra 19% do chute | scikit-learn, TF-IDF |

## Estrutura
```
docs/        página do portfólio (HTML e CSS puros, publicada pelo GitHub Pages)
projetos/
  NN-nome/
    README.md     o estudo de caso
    src/          código em Python
    notebooks/    o passo a passo com gráficos
    dados/        dados ou cópia dos dados públicos
    figuras/      gráficos gerados
tests/       testes com pytest (rodam no GitHub Actions a cada push)
```

## Rodar tudo
```bash
pip install -r requirements.txt
python projetos/01-inadimplencia-familias/src/analise.py
python projetos/03-triagem-chamados/src/gerar_dados.py && python projetos/03-triagem-chamados/src/modelo.py
pytest -q tests   # testes rápidos das funções principais
```

---
**EN:** Integration analyst moving into data science. Projects on Brazilian household delinquency (Central Bank data), primary-care access in São Paulo (Census + SUS registry) and support-ticket triage with NLP.
