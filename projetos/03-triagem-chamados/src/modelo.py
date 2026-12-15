"""Triagem automática de chamados: classifica o texto do chamado por assunto.

Compara um modelo base (chutar sempre a categoria mais comum) com
TF-IDF + Regressão Logística. Gera figuras e resultados.md.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

STOP = ("a o e é de da do das dos em no na nos nas um uma para por com sem que se não "
        "já isso só ao aos os as foi está desde de novo hoje ontem bom dia boa tarde olá oi pessoal "
        "equipe urgente segue print podem verificar muito também alguns sei").split()

BASE = Path(__file__).resolve().parent.parent
FIGS = BASE / "figuras"; FIGS.mkdir(exist_ok=True)
PAPEL, TINTA, CINZA, DESTAQUE, AZUL = "#fdfdfb", "#16161d", "#7c7f92", "#ff4f98", "#2340d8"
plt.rcParams.update({"figure.facecolor": PAPEL, "axes.facecolor": PAPEL, "savefig.facecolor": PAPEL,
                     "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA})


def carregar() -> pd.DataFrame:
    return pd.read_csv(BASE / "dados" / "chamados_sinteticos.csv")


def treinar(df: pd.DataFrame):
    X_tr, X_te, y_tr, y_te = train_test_split(df["texto"], df["categoria"], test_size=.25,
                                              random_state=42, stratify=df["categoria"])
    base = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
    modelo = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, stop_words=STOP),
                           LogisticRegression(max_iter=2000))
    modelo.fit(X_tr, y_tr)
    return base, modelo, X_te, y_te


def palavras_chave(modelo, n: int = 5) -> dict:
    vec, clf = modelo.named_steps["tfidfvectorizer"], modelo.named_steps["logisticregression"]
    termos = np.array(vec.get_feature_names_out())
    return {c: list(termos[np.argsort(clf.coef_[i])[::-1][:n]]) for i, c in enumerate(clf.classes_)}


def figuras(df, modelo, X_te, y_te) -> None:
    classes = modelo.classes_
    cm = confusion_matrix(y_te, modelo.predict(X_te), labels=classes, normalize="true")
    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.imshow(cm, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("r", [PAPEL, AZUL]))
    ax.set_xticks(range(len(classes)), classes, rotation=35, ha="right"); ax.set_yticks(range(len(classes)), classes)
    for i in range(len(classes)):
        for j in range(len(classes)):
            ax.text(j, i, f"{cm[i, j]:.0%}", ha="center", va="center", fontsize=9,
                    color="white" if cm[i, j] > .5 else TINTA)
    ax.set_xlabel("categoria prevista"); ax.set_ylabel("categoria real")
    ax.set_title("Onde o modelo acerta e onde confunde", loc="left", color=TINTA)
    fig.tight_layout(); fig.savefig(FIGS / "01_matriz_confusao.png", dpi=160); plt.close(fig)

    tempo = df.groupby("categoria")["horas_ate_resolver"].median().sort_values()
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.barh(tempo.index, tempo.values, color=[DESTAQUE if v == tempo.max() else AZUL for v in tempo.values])
    ax.set_xlabel("mediana de horas até resolver")
    ax.set_title("Tempo de resolução por assunto (dados simulados)", loc="left", color=TINTA)
    fig.tight_layout(); fig.savefig(FIGS / "02_tempo_por_categoria.png", dpi=160); plt.close(fig)


def resumo(base, modelo, X_te, y_te, df) -> str:
    pred = modelo.predict(X_te)
    acc_b, acc_m = accuracy_score(y_te, base.predict(X_te)), accuracy_score(y_te, pred)
    f1 = f1_score(y_te, pred, average="macro")
    rel = classification_report(y_te, pred, output_dict=True)
    pior = min(modelo.classes_, key=lambda c: rel[c]["f1-score"])
    chaves = palavras_chave(modelo)
    linhas = ["# Resultados (gerados automaticamente)", "",
              f"- {len(df)} chamados simulados, 6 assuntos; 25% separados para teste ({len(y_te)}).",
              f"- Modelo base (chuta sempre o assunto mais comum): acurácia {acc_b:.0%}.",
              f"- TF-IDF + Regressão Logística: **acurácia {acc_m:.0%}**, F1 macro {f1:.2f}.",
              f"- Assunto mais difícil: {pior} (F1 {rel[pior]['f1-score']:.2f}).",
              "- Lembrete: ~8% dos rótulos foram trocados de propósito, então 100% não é possível nem desejável.",
              "", "Palavras que mais puxam cada assunto:"]
    linhas += [f"- {c}: {', '.join(p)}" for c, p in chaves.items()]
    texto = "\n".join(linhas) + "\n"
    return re.sub(r"(\d)\.(\d)", r"\1,\2", texto)  # decimal com vírgula


if __name__ == "__main__":
    df = carregar()
    base, modelo, X_te, y_te = treinar(df)
    figuras(df, modelo, X_te, y_te)
    texto = resumo(base, modelo, X_te, y_te, df)
    (BASE / "resultados.md").write_text(texto, encoding="utf-8")
    print(texto)
