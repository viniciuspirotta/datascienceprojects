"""Inadimplência das famílias brasileiras (2015-2026).

Baixa as séries do Banco Central (API SGS). Se a API não responder,
usa a cópia salva em ../dados. Gera figuras em ../figuras e um resumo
com os números principais em ../resultados.md.
"""
import re
from pathlib import Path
import json
import urllib.request

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
DADOS, FIGS = BASE / "dados", BASE / "figuras"
FIGS.mkdir(exist_ok=True)

SERIES = {
    "inadimplencia_pf": (21084, "sgs_21084_inadimplencia_pf.csv"),
    "selic": (4189, "sgs_4189_selic_mensal_anualizada.csv"),
    "endividamento": (29037, "sgs_29037_endividamento_familias.csv"),
}

# paleta do portfólio: branco, azul risográfico e rosa
PAPEL, TINTA, CINZA, DESTAQUE, AZUL = "#fdfdfb", "#16161d", "#7c7f92", "#ff4f98", "#2340d8"
plt.rcParams.update({
    "figure.facecolor": PAPEL, "axes.facecolor": PAPEL, "savefig.facecolor": PAPEL,
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": CINZA,
    "axes.labelcolor": TINTA, "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
})


def baixar(codigo: int, inicio: str = "01/01/2015") -> pd.Series:
    url = (f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
           f"?formato=json&dataInicial={inicio}")
    with urllib.request.urlopen(url, timeout=20) as r:
        dados = json.load(r)
    s = pd.Series({pd.to_datetime(d["data"], dayfirst=True): float(d["valor"]) for d in dados})
    return s.sort_index()


def carregar() -> tuple[pd.DataFrame, str]:
    series, origem = {}, "API do Banco Central"
    for nome, (codigo, arquivo) in SERIES.items():
        try:
            series[nome] = baixar(codigo)
        except Exception:
            s = pd.read_csv(DADOS / arquivo, parse_dates=["data"]).set_index("data")["valor"]
            series[nome] = s
            origem = "cópia das séries do Banco Central salva em dados/ (baixada em 15/12/2026)"
    return pd.DataFrame(series), origem


def melhor_defasagem(df: pd.DataFrame, max_lag: int = 24) -> pd.Series:
    """Correlação entre inadimplência hoje e Selic de k meses atrás."""
    base = df[["inadimplencia_pf", "selic"]].dropna()
    return pd.Series({k: base["inadimplencia_pf"].corr(base["selic"].shift(k))
                      for k in range(max_lag + 1)})


def figuras(df: pd.DataFrame, corr: pd.Series) -> None:
    inad = df["inadimplencia_pf"].dropna()

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(inad.index, inad, color=AZUL, lw=2)
    topo = inad.idxmax()
    ax.scatter([topo], [inad.max()], color=DESTAQUE, zorder=3)
    ax.annotate(f"{inad.max():.2f}% em {topo:%m/%Y}", (topo, inad.max()),
                xytext=(-150, -6), textcoords="offset points", color=DESTAQUE)
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-01"), color=CINZA, alpha=.12)
    ax.text(pd.Timestamp("2020-04-01"), inad.min() + .05, "pandemia", color=CINZA, fontsize=9)
    ax.set_title("Inadimplência das pessoas físicas (% da carteira com atraso > 90 dias)",
                 loc="left", color=TINTA, fontsize=12)
    ax.set_ylabel("%")
    fig.text(0.01, 0.01, "Fonte: Banco Central do Brasil, SGS 21084", color=CINZA, fontsize=8)
    fig.tight_layout(); fig.savefig(FIGS / "01_inadimplencia_pf.png", dpi=160); plt.close(fig)

    k = int(corr.idxmax())
    fig, ax1 = plt.subplots(figsize=(9, 4.2))
    ax1.plot(inad.index, inad, color=AZUL, lw=2, label="Inadimplência PF (%)")
    ax2 = ax1.twinx()
    selic_desl = df["selic"].shift(k).dropna()
    ax2.plot(selic_desl.index, selic_desl, color=DESTAQUE, lw=1.4, ls="--",
             label=f"Selic de {k} meses antes (% a.a.)")
    ax2.spines["right"].set_visible(True)
    ax1.set_title(f"A inadimplência acompanha a Selic com cerca de {k} meses de atraso",
                  loc="left", color=TINTA, fontsize=12)
    l1, n1 = ax1.get_legend_handles_labels(); l2, n2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, n1 + n2, frameon=False, loc="lower left", fontsize=9)
    fig.text(0.01, 0.01, "Fonte: Banco Central do Brasil, SGS 21084 e 4189", color=CINZA, fontsize=8)
    fig.tight_layout(); fig.savefig(FIGS / "02_selic_defasada.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.bar(corr.index, corr.values, color=[DESTAQUE if i == k else CINZA for i in corr.index])
    ax.set_xlabel("defasagem da Selic (meses)"); ax.set_ylabel("correlação")
    ax.set_title("Correlação entre inadimplência e Selic defasada", loc="left", color=TINTA, fontsize=12)
    fig.tight_layout(); fig.savefig(FIGS / "03_correlacao_defasagem.png", dpi=160); plt.close(fig)

    end = df["endividamento"].dropna()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.fill_between(end.index, end, end.min() - 1, color=CINZA, alpha=.18)
    ax.plot(end.index, end, color=TINTA, lw=1.6)
    ax.set_title("Dívida das famílias com bancos, em % da renda de 12 meses", loc="left",
                 color=TINTA, fontsize=12)
    fig.text(0.01, 0.01, "Fonte: Banco Central do Brasil, SGS 29037", color=CINZA, fontsize=8)
    fig.tight_layout(); fig.savefig(FIGS / "04_endividamento.png", dpi=160); plt.close(fig)


def resumo(df: pd.DataFrame, corr: pd.Series, origem: str) -> str:
    inad, end = df["inadimplencia_pf"].dropna(), df["endividamento"].dropna()
    k = int(corr.idxmax())
    vale = inad.loc["2020":"2021"]
    linhas = [
        "# Resultados (gerados automaticamente)", "",
        f"- Dados: {origem}. Última leitura de inadimplência: {inad.index[-1]:%m/%Y}.",
        f"- Inadimplência PF agora: **{inad.iloc[-1]:.2f}%**, o maior valor da série desde 2015 "
        f"(antes o pico era {inad.loc[:'2024'].max():.2f}% em {inad.loc[:'2024'].idxmax():%m/%Y})."
        if inad.idxmax() == inad.index[-1] else
        f"- Inadimplência PF agora: **{inad.iloc[-1]:.2f}%** (pico de {inad.max():.2f}% em {inad.idxmax():%m/%Y}).",
        f"- Menor valor: {vale.min():.2f}% em {vale.idxmin():%m/%Y}, durante a pandemia "
        "(período de renegociações em massa e auxílio emergencial).",
        f"- A correlação com a Selic é mais forte com **{k} meses de defasagem** "
        f"(r = {corr.max():.2f}, contra r = {corr.iloc[0]:.2f} sem defasagem).",
        f"- Dívida das famílias com bancos: {end.iloc[-1]:.1f}% da renda anual em {end.index[-1]:%m/%Y}, "
        f"contra {end.loc['2017'].min():.1f}% no fim de 2017.",
        "", "Correlação não é causa: o resultado mostra um padrão, não prova que a Selic sozinha explica a inadimplência.",
    ]
    texto = "\n".join(linhas) + "\n"
    return re.sub(r"(\d)\.(\d)", r"\1,\2", texto)  # decimal com vírgula


if __name__ == "__main__":
    df, origem = carregar()
    corr = melhor_defasagem(df)
    figuras(df, corr)
    texto = resumo(df, corr, origem)
    (BASE / "resultados.md").write_text(texto, encoding="utf-8")
    print(texto)
