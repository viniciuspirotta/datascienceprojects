import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent / "projetos"
sys.path.insert(0, str(RAIZ / "01-inadimplencia-familias" / "src"))
sys.path.insert(0, str(RAIZ / "02-desertos-saude-sp" / "src"))
sys.path.insert(0, str(RAIZ / "03-triagem-chamados" / "src"))

import analise
import desertos
import gerar_dados


def test_defasagem_acha_o_atraso_certo():
    datas = pd.date_range("2015-01-01", periods=60, freq="MS")
    selic = pd.Series(range(60), index=datas, dtype=float) % 17
    df = pd.DataFrame({"selic": selic, "inadimplencia_pf": selic.shift(4)})
    assert analise.melhor_defasagem(df, 10).idxmax() == 4


def test_juntar_trata_municipio_sem_ubs():
    pop = pd.DataFrame({"cod_ibge": ["3500105", "3500204"], "municipio": ["A", "B"],
                        "populacao": [10_000, 5_000], "cod6": ["350010", "350020"]})
    ubs = pd.DataFrame({"cod6": ["350010"], "ubs": [2]})
    df = desertos.juntar(pop, ubs).set_index("municipio")
    assert df.loc["A", "hab_por_ubs"] == 5_000
    assert df.loc["B", "ubs"] == 0 and bool(df.loc["B", "deserto"])


def test_ubs_filtra_tipo_e_estado():
    cnes = pd.DataFrame({"CO_IBGE": ["350010", "350010", "330010"], "TP_UNIDADE": ["02", "05", "01"]})
    out = desertos.ubs_por_municipio(cnes)
    assert out.to_dict("records") == [{"cod6": "350010", "ubs": 1}]


def test_dados_sinteticos_sao_reprodutiveis():
    gerar_dados.random.seed(42)
    a = gerar_dados.gerar(50)
    gerar_dados.random.seed(42)
    b = gerar_dados.gerar(50)
    assert a.equals(b)
