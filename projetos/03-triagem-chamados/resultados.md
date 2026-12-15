# Resultados (gerados automaticamente)

- 3000 chamados simulados, 6 assuntos; 25% separados para teste (750).
- Modelo base (chuta sempre o assunto mais comum): acurácia 19%.
- TF-IDF + Regressão Logística: **acurácia 85%**, F1 macro 0,85.
- Assunto mais difícil: Discador/Telefonia (F1 0,80).
- Lembrete: ~8% dos rótulos foram trocados de propósito, então 100% não é possível nem desejável.

Palavras que mais puxam cada assunto:
- Acesso/Login: sistema, senha, entrar, acesso, entrar sistema
- Cálculo/Boleto: acordo, boleto, boleto registrou, aplicado, calculada vencimento
- Discador/Telefonia: discador, ligando, ligações, áudio, ramal
- Importação de arquivo: arquivo, importação, carga, remessa, duplicidade
- Integração/API: webservice, api, erp atrasada, timeout, erp
- Relatórios: relatório, demora, excel, coluna, produtividade
