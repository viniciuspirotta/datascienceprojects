# Triagem automática de chamados de suporte

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/viniciuspirotta/datascienceprojects/blob/main/projetos/03-triagem-chamados/notebooks/triagem_chamados.ipynb)

> Um modelo simples de texto acerta o assunto de **85%** dos chamados só pelo que o cliente escreveu. Chutar o assunto mais comum acerta 19%.

![Matriz de confusão](figuras/01_matriz_confusao.png)

## Por que esse projeto
Trabalhei de 2019 a 2024 no suporte de software, lendo e encaminhando chamados um a um. Quis testar se dá para automatizar a primeira triagem e mandar cada chamado direto para a fila certa.

## Dados
3.000 chamados **simulados** de uma plataforma de cobrança fictícia, em 6 assuntos: Integração/API, Importação de arquivo, Acesso/Login, Relatórios, Cálculo/Boleto e Discador/Telefonia.

Chamados reais têm dados pessoais (LGPD), por isso gerei os dados em `src/gerar_dados.py`, com o ruído que aparece na vida real: frases genéricas ("aconteceu de novo"), erros de digitação, chamados que misturam dois assuntos e cerca de 8% de rótulos trocados.

## O que fiz
- Transformei o texto em números com **TF-IDF** (palavras e pares de palavras, sem palavras vazias do português).
- Treinei uma **Regressão Logística** com 75% dos chamados e testei nos outros 25%.
- Comparei com um modelo base que chuta sempre o assunto mais comum.
- Olhei quais palavras mais pesam em cada assunto, para o modelo não ser uma caixa-preta.

## Resultados
| Modelo | Acurácia | F1 macro |
|---|---|---|
| Base (assunto mais comum) | 19% | — |
| TF-IDF + Regressão Logística | **85%** | **0,85** |

- O assunto mais difícil é Discador/Telefonia (F1 0,80), que mais se confunde com chamados mistos.
- As palavras mais fortes fazem sentido: "boleto" e "acordo" para Cálculo/Boleto, "arquivo", "carga" e "remessa" para Importação, "senha" e "acesso" para Acesso/Login.

## E daí? O que isso ajuda a decidir
Numa central com centenas de chamados por dia, o modelo pode sugerir a fila assim que o chamado chega. A pessoa da triagem só confere os casos em que o modelo está inseguro, em vez de ler todos.

## Como foi feito (parte técnica)

**Passo a passo**
1. **Dados:** `gerar_dados.py` monta cada chamado juntando uma abertura ("bom dia,"), uma frase típica do assunto e, às vezes, uma frase genérica, um segundo assunto ou um erro de digitação. Uma semente fixa (`random.seed(42)`) garante os mesmos dados toda vez.
2. **Divisão:** `train_test_split` com 75% para treino e 25% para teste, estratificado para manter a proporção de cada assunto.
3. **Texto em números:** `TfidfVectorizer` com palavras e pares de palavras (`ngram_range=(1, 2)`) e uma lista de palavras vazias do português ("de", "o", "bom dia").
4. **Modelo:** `LogisticRegression` dentro de um `Pipeline`, para o mesmo pré-processamento valer no treino e na previsão.
5. **Avaliação:** acurácia e F1 macro (que dá o mesmo peso a cada assunto), matriz de confusão e as palavras com mais peso em cada assunto.

**Ferramentas e por quê**
| Ferramenta | Para quê | Por que essa |
|---|---|---|
| scikit-learn | TF-IDF, modelo, métricas | padrão de mercado para ML clássico, rápido e explicável |
| Regressão Logística | classificar | simples, treina em segundos e mostra quais palavras pesam |
| `DummyClassifier` | modelo base | sem uma base de comparação, 85% não diz nada |
| matplotlib | matriz de confusão e tempos | mostra onde o modelo erra, não só quanto |

**O trecho principal**
```python
modelo = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, stop_words=STOP),
    LogisticRegression(max_iter=2000),
)
modelo.fit(X_treino, y_treino)
```

**Desafios**
- A primeira versão acertava 89%, mas as palavras mais fortes eram "em", "das" e "urgente". Isso mostrava que o modelo usava ruído. Com a lista de palavras vazias do português e a regularização padrão do modelo, a acurácia caiu para 85%, mas as palavras passaram a fazer sentido. Preferi o modelo mais honesto.
- Dados perfeitos dariam 100% e não ensinariam nada. Por isso pus ruído de propósito.

## Limitações
Os dados são simulados: o resultado mostra que o método funciona, não o desempenho num suporte real. O próximo passo é sugerir as duas filas mais prováveis para chamados mistos e testar com dados reais anonimizados.

## Como rodar
```bash
pip install pandas scikit-learn matplotlib
python src/gerar_dados.py   # cria dados/chamados_sinteticos.csv
python src/modelo.py        # treina, gera figuras/ e resultados.md
```

---
**EN summary:** Support-ticket triage with NLP. On 3,000 simulated tickets (real ones contain personal data), TF-IDF + Logistic Regression routes tickets to the right queue with 85% accuracy (vs. 19% baseline), with interpretable keywords per class. Stack: Python, pandas, scikit-learn.
