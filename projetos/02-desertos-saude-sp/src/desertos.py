"""Desertos de atenção básica no estado de São Paulo.

Cruza a população do Censo 2022 (IBGE) com as Unidades Básicas de Saúde
do CNES (DATASUS) por município e aponta onde há mais gente por UBS.

Fontes:
- População: API de agregados do IBGE, tabela 4709, variável 93 (Censo 2022).
- Malha municipal: API de malhas do IBGE.
- Estabelecimentos: arquivo CSV do CNES no OpenDataSUS
  (https://opendatasus.saude.gov.br/dataset/cnes-cadastro-nacional-de-estabelecimentos-de-saude).
  Baixe, descompacte e salve em dados/ com o nome cnes_estabelecimentos.csv.
"""
import re
from pathlib import Path
import json
import urllib.request

import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
DADOS, FIGS = BASE / "dados", BASE / "figuras"
FIGS.mkdir(exist_ok=True)
UF = "35"  # São Paulo
URL_POP = ("https://servicodados.ibge.gov.br/api/v3/agregados/4709/periodos/2022/"
           f"variaveis/93?localidades=N6[N3[{UF}]]")
URL_MALHA = (f"https://servicodados.ibge.gov.br/api/v3/malhas/estados/{UF}"
             "?formato=application/vnd.geo+json&intrarregiao=municipio&qualidade=minima")
TIPOS_UBS = {1, 2}  # 1 = posto de saúde, 2 = centro de saúde / unidade básica

PAPEL, TINTA, CINZA, DESTAQUE, AZUL = "#fdfdfb", "#16161d", "#7c7f92", "#ff4f98", "#2340d8"
plt.rcParams.update({"figure.facecolor": PAPEL, "axes.facecolor": PAPEL, "savefig.facecolor": PAPEL,
                     "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA})


def _json(url: str, cache: Path):
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    with urllib.request.urlopen(url, timeout=60) as r:
        dados = json.load(r)
    cache.write_text(json.dumps(dados), encoding="utf-8")
    return dados


def populacao(bruto=None) -> pd.DataFrame:
    bruto = bruto if bruto is not None else _json(URL_POP, DADOS / "ibge_pop_2022_sp.json")
    linhas = [{"cod_ibge": s["localidade"]["id"], "municipio": s["localidade"]["nome"].replace(" - SP", ""),
               "populacao": int(s["serie"]["2022"])}
              for s in bruto[0]["resultados"][0]["series"]]
    df = pd.DataFrame(linhas)
    df["cod6"] = df["cod_ibge"].str[:6]  # o CNES usa o código do IBGE sem o dígito verificador
    return df


def _coluna(df: pd.DataFrame, opcoes: list[str]) -> str:
    for c in opcoes:
        if c in df.columns:
            return c
    raise KeyError(f"Nenhuma das colunas {opcoes} no arquivo do CNES. Colunas encontradas: {list(df.columns)[:40]}")


def ubs_por_municipio(cnes: pd.DataFrame | None = None) -> pd.DataFrame:
    if cnes is None:
        arq = DADOS / "cnes_estabelecimentos.csv"
        if not arq.exists():
            raise FileNotFoundError(f"Baixe o CSV do CNES e salve em {arq}. Veja o README.")
        cnes = pd.read_csv(arq, sep=None, engine="python", dtype=str, encoding="latin-1")
    cnes = cnes.rename(columns=lambda c: c.strip().upper())
    c_mun = _coluna(cnes, ["CO_IBGE", "CO_MUNICIPIO_GESTOR", "CO_MUNICIPIO", "CODUFMUN"])
    c_tipo = _coluna(cnes, ["TP_UNIDADE", "CO_TIPO_UNIDADE", "TIPO_UNIDADE"])
    cnes = cnes.assign(cod6=cnes[c_mun].str.strip().str[:6],
                       tipo=pd.to_numeric(cnes[c_tipo], errors="coerce"))
    ubs = cnes[cnes["cod6"].str.startswith(UF) & cnes["tipo"].isin(TIPOS_UBS)]
    return ubs.groupby("cod6").size().rename("ubs").reset_index()


def juntar(pop: pd.DataFrame, ubs: pd.DataFrame) -> pd.DataFrame:
    df = pop.merge(ubs, on="cod6", how="left").fillna({"ubs": 0})
    df["ubs"] = df["ubs"].astype(int)
    df["hab_por_ubs"] = df["populacao"] / df["ubs"].where(df["ubs"] > 0)
    df["ubs_10mil"] = df["ubs"] / df["populacao"] * 10_000
    corte = df["hab_por_ubs"].quantile(.9)
    df["deserto"] = (df["ubs"] == 0) | (df["hab_por_ubs"] >= corte)
    return df.sort_values("hab_por_ubs", ascending=False)


def figuras(df: pd.DataFrame, malha=None) -> None:
    top = df.dropna(subset=["hab_por_ubs"]).head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.barh(top["municipio"], top["hab_por_ubs"], color=AZUL)
    med = df["hab_por_ubs"].median()
    ax.axvline(med, color=DESTAQUE, ls="--"); ax.text(med, -1.2, f" mediana do estado: {med:,.0f}".replace(",", "."), color=DESTAQUE, fontsize=9)
    ax.set_xlabel("habitantes por UBS")
    ax.set_title("Os 15 municípios com mais gente por UBS", loc="left", color=TINTA)
    fig.text(.01, .01, "Fontes: IBGE, Censo 2022; CNES/DATASUS", color=CINZA, fontsize=8)
    fig.tight_layout(); fig.savefig(FIGS / "01_ranking.png", dpi=160); plt.close(fig)

    try:
        import geopandas as gpd
    except ImportError:
        print("geopandas não instalado: mapa pulado (no Colab ele já vem).")
        return
    malha = malha if malha is not None else _json(URL_MALHA, DADOS / "ibge_malha_sp.json")
    gdf = gpd.GeoDataFrame.from_features(malha["features"])
    gdf["cod_ibge"] = gdf["codarea"].astype(str)
    gdf = gdf.merge(df, on="cod_ibge", how="left")
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("r", ["#e8ecff", AZUL])
    fig, ax = plt.subplots(figsize=(9, 7))
    gdf.plot(column="ubs_10mil", ax=ax, cmap=cmap, edgecolor=PAPEL, linewidth=.2, legend=True,
             legend_kwds={"label": "UBS por 10 mil habitantes", "shrink": .6})
    gdf[gdf["deserto"] == True].boundary.plot(ax=ax, color=DESTAQUE, linewidth=.9)
    ax.set_axis_off()
    ax.set_title("Atenção básica no estado de SP (contorno rosa: 10% com mais gente por UBS)",
                 loc="left", color=TINTA, fontsize=11)
    fig.tight_layout(); fig.savefig(FIGS / "02_mapa.png", dpi=160); plt.close(fig)


def resumo(df: pd.DataFrame) -> str:
    d = df[df["deserto"]]
    fmt = lambda n: f"{n:,.0f}".replace(",", ".")
    pior = df.dropna(subset=["hab_por_ubs"]).iloc[0]
    linhas = ["# Resultados (gerados automaticamente)", "",
              f"- {len(df)} municípios, {fmt(df['ubs'].sum())} UBS e {fmt(df['populacao'].sum())} habitantes.",
              f"- Mediana do estado: {fmt(df['hab_por_ubs'].median())} habitantes por UBS.",
              f"- Pior caso: **{pior['municipio']}**, com {fmt(pior['hab_por_ubs'])} habitantes por UBS.",
              f"- {len(d)} municípios no grupo de 'deserto' (10% com mais gente por UBS ou sem UBS), "
              f"onde moram {fmt(d['populacao'].sum())} pessoas ({d['populacao'].sum() / df['populacao'].sum():.0%} do estado).",
              f"- Municípios sem nenhuma UBS cadastrada: {int((df['ubs'] == 0).sum())}.",
              "", "Contar UBS não mede tamanho, equipes nem horário de cada unidade. É um primeiro retrato."]
    texto = "\n".join(linhas) + "\n"
    return re.sub(r"(\d)\.(\d)", r"\1,\2", texto)  # decimal com vírgula


if __name__ == "__main__":
    df = juntar(populacao(), ubs_por_municipio())
    df.to_csv(DADOS / "resultado_municipios.csv", index=False)
    figuras(df)
    texto = resumo(df)
    (BASE / "resultados.md").write_text(texto, encoding="utf-8")
    print(texto)
