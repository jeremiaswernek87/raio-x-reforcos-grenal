#!/usr/bin/env python3
"""Gera painel/reforcos_painel.csv: as colunas que o painel de filtros usa, com rótulos limpos."""
import csv
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
JANELA = {"inicio_de_ano (jan-abr)": "Início do ano (jan–abr)", "meio_de_ano (jun-set)": "Meio do ano (jun–set)", "fora_de_janela": "Fora de janela"}
TIPO = {"compra": "Compra", "emprestimo": "Empréstimo", "emprestimo_pago": "Empréstimo pago", "livre": "Livre", "nao_informado": "Não informado"}
SIT = {"reforço novo": "Reforço novo", "retorno (segunda passagem)": "Retorno", "efetivação (já estava no clube)": "Efetivação"}
r = list(csv.DictReader(open(RAIZ / "dados" / "reforcos_cruzado.csv", encoding="utf-8")))
campos = ["id", "clube", "jogador", "posicao", "nacionalidade", "estrangeiro", "idade", "chegada", "ano", "janela", "diretor",
          "clube_origem", "liga_origem", "pais_origem", "tipo", "situacao", "valor_pago_eur_mi", "jogos", "titular", "minutos",
          "gols", "assistencias", "ga", "n_titulos", "titulos", "premios", "dias_lesionado"]
with open(RAIZ / "painel" / "reforcos_painel.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(campos)
    for i, l in enumerate(r):
        w.writerow([i + 1, l["clube"], l["jogador"], l["posicao"], l["nacionalidade"] or "Não informada", l["estrangeiro"],
                    l["idade_na_chegada"], l["data_chegada"], l["ano"], JANELA[l["janela"]], l["diretor_executivo"],
                    l["clube_origem"], l["liga_origem"] or "Não informada", l["pais_origem"] or "Não informado",
                    TIPO[l["tipo_chegada"]], SIT[l["situacao"]], l["valor_pago_eur_mi"], l["jogos"], l["titular"], l["minutos"],
                    l["gols"], l["assistencias"], l["ga"], l["n_titulos"], l["titulos"], l["premios_individuais"], l["dias_lesionado"]])
print(len(r))
