"""Gera chamados de suporte SINTÉTICOS de uma plataforma de cobrança fictícia.

Chamados reais têm dados pessoais (LGPD), então o conjunto é simulado a partir
de padrões comuns de suporte. Há ruído de propósito: frases genéricas,
textos curtos, erros de digitação e ~8% de rótulos trocados, como na vida real.
"""
import random
from pathlib import Path
import pandas as pd

random.seed(42)
SAIDA = Path(__file__).resolve().parent.parent / "dados" / "chamados_sinteticos.csv"

CATEGORIAS = {
    "Integração/API": (["a integração parou de enviar os títulos", "a api está retornando erro 500",
        "o webservice não responde desde ontem", "token da api expirou e não consigo gerar outro",
        "o endpoint de baixa devolve timeout", "json de retorno veio com campo nulo",
        "erro 401 ao chamar a api de acordos", "a sincronização com o erp está atrasada"], 1.0, 8),
    "Importação de arquivo": (["o arquivo de carga foi rejeitado", "layout do arquivo deu erro na linha 230",
        "importação travou em processando", "csv com separador errado não sobe",
        "faltaram clientes depois da importação", "remessa importada em duplicidade",
        "o arquivo de baixa não foi processado", "carga diária não rodou hoje"], 1.2, 6),
    "Acesso/Login": (["não consigo entrar no sistema", "usuário bloqueado após tentar a senha",
        "preciso liberar acesso para um operador novo", "link de redefinir senha não chega",
        "perfil sem permissão para ver a tela de acordos", "sessão cai a cada cinco minutos"], 1.0, 2),
    "Relatórios": (["relatório de repasse veio com valor diferente", "o relatório não exporta para excel",
        "coluna de desconto sumiu do relatório", "relatório de produtividade demora muito",
        "total do relatório não bate com a tela", "preciso de um filtro por carteira no relatório"], 0.9, 12),
    "Cálculo/Boleto": (["o boleto saiu com juros errados", "desconto do acordo não foi aplicado",
        "parcela calculada com vencimento no feriado", "honorário cobrado em dobro no acordo",
        "boleto não registrou no banco", "simulação de acordo mostra valor diferente do boleto"], 1.1, 10),
    "Discador/Telefonia": (["o discador não está ligando", "ligações caindo no meio da conversa",
        "retorno do discador não atualiza o status", "ramal do operador sem áudio",
        "campanha de discagem não carregou a lista", "gravação das ligações não aparece"], 0.8, 4),
}
ABERTURAS = ["bom dia,", "olá equipe,", "boa tarde.", "urgente:", "pessoal,", "", "", "oi,"]
GENERICOS = ["desde ontem", "não sei o que aconteceu", "isso está impactando a operação",
             "o cliente está reclamando", "aconteceu de novo", "podem verificar?", "segue print",
             "acontece só com alguns usuários", "já tentei de novo e nada", "preciso de retorno hoje"]


def erro_digitacao(t: str) -> str:
    if len(t) < 10 or random.random() > .25:
        return t
    i = random.randrange(1, len(t) - 1)
    return t[:i] + t[i + 1:]


def gerar(n: int = 3000) -> pd.DataFrame:
    nomes = list(CATEGORIAS)
    pesos = [CATEGORIAS[c][1] for c in nomes]
    linhas = []
    for i in range(n):
        cat = random.choices(nomes, pesos)[0]
        frases, _, horas = CATEGORIAS[cat]
        partes = [random.choice(ABERTURAS), random.choice(frases)]
        if random.random() < .6:
            partes.append(random.choice(GENERICOS))
        if random.random() < .15:  # chamado que mistura assuntos
            outra = random.choice([c for c in nomes if c != cat])
            partes.append("e também " + random.choice(CATEGORIAS[outra][0]))
        texto = erro_digitacao(" ".join(p for p in partes if p))
        rotulo = cat if random.random() > .08 else random.choice(nomes)
        prioridade = random.choices(["baixa", "média", "alta"], [3, 5, 2])[0]
        fator = {"baixa": 1.4, "média": 1.0, "alta": .6}[prioridade]
        tempo = round(random.lognormvariate(0, .6) * horas * fator, 1)
        linhas.append({"id": i + 1, "texto": texto, "categoria": rotulo,
                       "prioridade": prioridade, "horas_ate_resolver": tempo})
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    df = gerar()
    SAIDA.parent.mkdir(exist_ok=True)
    df.to_csv(SAIDA, index=False)
    print(df.shape); print(df.categoria.value_counts())
