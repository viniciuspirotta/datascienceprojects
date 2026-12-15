# Desertos de atenção básica no estado de São Paulo

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/viniciuspirotta/datascienceprojects/blob/main/projetos/02-desertos-saude-sp/notebooks/desertos_saude_sp.ipynb)

> Onde há gente demais para poucas Unidades Básicas de Saúde? Um mapa por município cruzando o Censo 2022 com o cadastro de estabelecimentos do SUS.

**Status:** código pronto e testado. Os resultados aparecem quando o notebook roda com o arquivo do CNES.

## Por que esse projeto
A UBS é a porta de entrada do SUS. Quando uma cidade tem poucas unidades para muita gente, a fila cresce e o problema chega mais grave ao hospital. Quis ver quais municípios paulistas estão nessa situação, com dados abertos.

## Pergunta
Em quais municípios de SP há mais habitantes por UBS, e quantas pessoas moram nesses "desertos"?

## Dados
| Dado | Fonte | Como entra |
|---|---|---|
| População 2022 por município | IBGE, Censo 2022 (API de agregados, tabela 4709, variável 93) | baixa sozinho |
| Unidades de saúde | CNES / DATASUS, no [OpenDataSUS](https://opendatasus.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude) | baixar o CSV e salvar como `dados/cnes_estabelecimentos.csv` |
| Malha municipal | IBGE (API de malhas) | baixa sozinho |

## O que faço
- Filtro as UBS (tipos 1 e 2 do CNES) no estado de SP e conto por município.
- Junto com a população pelo código do IBGE (o CNES usa o código sem o último dígito).
- Calculo habitantes por UBS e UBS por 10 mil habitantes.
- Marco como "deserto" os 10% com mais habitantes por UBS e os municípios sem UBS cadastrada.
- Faço um ranking e um mapa coroplético com **geopandas**.

## Resultados
_Preenchidos depois da primeira execução (ver `resultados.md`)._

## E daí? O que isso ajuda a decidir
O ranking aponta onde uma nova UBS ou uma equipe de saúde da família atenderia mais gente que hoje está sem cobertura próxima. É um primeiro filtro para quem planeja saúde no estado.

## Como foi feito (parte técnica)

**Passo a passo**
1. **População:** a função `populacao()` chama a API de agregados do IBGE e transforma o JSON em uma tabela com código, nome e população de cada município.
2. **UBS:** `ubs_por_municipio()` lê o CSV do CNES, acha sozinha as colunas de município e tipo de unidade (os nomes mudam entre versões do arquivo), filtra SP e conta as UBS.
3. **Junção:** o CNES usa o código do IBGE com 6 dígitos e o IBGE usa 7. Crio a coluna `cod6` para juntar as duas fontes.
4. **Indicadores:** habitantes por UBS, UBS por 10 mil habitantes e a marcação de "deserto".
5. **Mapa:** geopandas lê a malha do IBGE em GeoJSON e pinta cada município.

**Ferramentas e por quê**
| Ferramenta | Para quê | Por que essa |
|---|---|---|
| pandas | ler, filtrar, juntar e agregar | o CNES tem centenas de milhares de linhas; `groupby` resolve em segundos |
| geopandas | mapa coroplético | junta tabela e geometria com o mesmo `merge` do pandas |
| APIs do IBGE | população e malha | dados oficiais, sempre atualizados, sem baixar arquivo na mão |
| Jupyter / Colab | rodar sem instalar nada | quem avalia abre e roda no navegador |

**O trecho principal**
```python
df = pop.merge(ubs, on="cod6", how="left").fillna({"ubs": 0})
df["hab_por_ubs"] = df["populacao"] / df["ubs"].where(df["ubs"] > 0)
corte = df["hab_por_ubs"].quantile(.9)
df["deserto"] = (df["ubs"] == 0) | (df["hab_por_ubs"] >= corte)
```

**Desafios**
- Códigos de município diferentes entre IBGE (7 dígitos) e CNES (6 dígitos).
- Município sem nenhuma UBS daria divisão por zero. Tratei como "deserto" direto.
- Testei o código com uma base de mentira, do mesmo formato, antes de rodar com os dados reais.

## Limitações
Contar unidades não mede tamanho, equipes nem horário. Cidades grandes escondem desigualdade entre bairros: o próximo passo é a capital por distrito, com distância até a UBS mais próxima.

## Como rodar
```bash
pip install pandas matplotlib geopandas
# salve dados/cnes_estabelecimentos.csv antes
python src/desertos.py
# ou abra notebooks/desertos_saude_sp.ipynb no Google Colab
```

---
**EN summary:** Primary-care "deserts" in São Paulo state: residents per public primary care unit (UBS) by municipality, joining the 2022 Census (IBGE API) with the national health facility registry (CNES/DATASUS), mapped with geopandas. Stack: Python, pandas, geopandas, public APIs.
