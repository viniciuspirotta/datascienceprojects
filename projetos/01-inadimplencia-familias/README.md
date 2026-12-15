# Inadimplência das famílias brasileiras (2015–2026)

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/viniciuspirotta/datascienceprojects/blob/main/projetos/01-inadimplencia-familias/notebooks/inadimplencia_familias.ipynb)

> A inadimplência das pessoas físicas chegou a **6,13%** em outubro de 2026, o maior nível desde 2015. E ela segue a Selic com cerca de **6 meses de atraso**.

![Inadimplência PF](figuras/01_inadimplencia_pf.png)

## Por que esse projeto
Trabalho com sistemas de cobrança (CRM de recuperação de crédito). Quis entender, com dados públicos, o que está por trás do aumento de contas em atraso que vejo no dia a dia.

## Pergunta
1. A inadimplência das famílias está no pior momento da década?
2. Quanto tempo leva para uma alta dos juros virar atraso nas contas?

## Dados
| Série | Código SGS | Frequência |
|---|---|---|
| Inadimplência da carteira de crédito, pessoas físicas (%) | 21084 | mensal |
| Selic acumulada no mês, anualizada (% a.a.) | 4189 | mensal |
| Endividamento das famílias em relação à renda de 12 meses (%) | 29037 | mensal |

Fonte: [API SGS do Banco Central](https://dadosabertos.bcb.gov.br/dataset/21084-inadimplencia-da-carteira-de-credito---pessoas-fisicas---total). O código baixa os dados na hora e, se a API falhar, usa a cópia em `dados/`.

## O que fiz
- Juntei as três séries por mês com **pandas**.
- Testei a correlação entre a inadimplência e a Selic deslocada de 0 a 24 meses, para achar a defasagem mais forte.
- Fiz os gráficos com **matplotlib**, com anotações direto no gráfico.

## Resultados
- Inadimplência PF em **6,13%** (10/2026). O pico anterior era 4,37% (05/2016).
- O menor valor foi 2,89% em 12/2020, no período de renegociações em massa e auxílio emergencial.
- A correlação com a Selic sobe de r = 0,69 (sem defasagem) para **r = 0,78 com 6 meses**.
- A dívida das famílias com bancos foi de 37,2% da renda (fim de 2017) para **50,0%** (09/2026).

![Selic defasada](figuras/02_selic_defasada.png)

## E daí? O que isso ajuda a decidir
Para uma empresa de cobrança, a defasagem é um aviso antecipado: quando a Selic sobe, dá para esperar mais contas em atraso uns 6 meses depois e preparar equipe, campanhas de renegociação e metas com antecedência.

## Como foi feito (parte técnica)

**Passo a passo**
1. **Coleta:** uma função `baixar()` chama a API SGS do Banco Central para cada série e devolve uma `pd.Series` com datas. Se a API falhar, o código lê a cópia em CSV, para o projeto nunca quebrar.
2. **Junção:** as três séries viram colunas de um mesmo `DataFrame`, alinhadas pela data (mês).
3. **Defasagem:** para k de 0 a 24 meses, desloco a Selic com `.shift(k)` e calculo a correlação de Pearson com a inadimplência. O k com maior correlação é a defasagem.
4. **Gráficos:** matplotlib, com anotação direto na linha (pico, mínimo, pandemia) em vez de legenda solta.
5. **Resumo automático:** o script escreve `resultados.md` com os números, assim texto e gráfico nunca ficam desatualizados um do outro.

**Ferramentas e por quê**
| Ferramenta | Para quê | Por que essa |
|---|---|---|
| Python + `urllib` | baixar os dados da API | sem dependência extra; a API devolve JSON simples |
| pandas | juntar séries por data, `shift`, `corr` | séries temporais com índice de data ficam a poucas linhas |
| matplotlib | gráficos | controle total do visual e das anotações |
| Jupyter | contar a história passo a passo | quem avalia lê o raciocínio junto com o código |

**O trecho principal**
```python
def melhor_defasagem(df, max_lag=24):
    base = df[["inadimplencia_pf", "selic"]].dropna()
    return pd.Series({k: base["inadimplencia_pf"].corr(base["selic"].shift(k))
                      for k in range(max_lag + 1)})
```

**Desafios**
- As séries terminam em meses diferentes (a Selic tem dados até dezembro, a inadimplência até outubro). Resolvi com `dropna()` depois da junção, para comparar só meses que existem nas duas.
- A API às vezes fica fora do ar. Guardar uma cópia dos dados deixa o projeto reproduzível.

## Limitações
Correlação não é causa. Desemprego, renda e oferta de crédito também pesam. As séries são nacionais e não mostram diferenças por região ou modalidade.

## Como rodar
```bash
pip install pandas matplotlib
python src/analise.py          # gera figuras/ e resultados.md
# ou abra notebooks/inadimplencia_familias.ipynb (funciona no Google Colab)
```

---
**EN summary:** Brazilian household loan delinquency hit 6.13% in Oct 2026, the highest since 2015. Using Central Bank open data (SGS API), I found it tracks the policy rate (Selic) with a ~6-month lag (r = 0.78). Stack: Python, pandas, matplotlib.
