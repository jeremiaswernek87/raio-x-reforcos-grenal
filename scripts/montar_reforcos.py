#!/usr/bin/env python3
"""Monta a lista de reforços de Grêmio e Inter (jan/2016 a dez/2026) a partir da coleta do Transfermarkt.

Lê:  bruto/raio_x_grenal_bruto.json  (chegadas por temporada, histórico de transferências e jogos de cada jogador)
Gera: dados/reforcos.csv

Uma linha por chegada. Ficam de fora: retornos de empréstimo e promoções da base do próprio clube.
"""
import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
bruto = json.loads((RAIZ / "bruto" / "raio_x_grenal_bruto.json").read_text(encoding="utf-8"))
NOME_TM = {"Grêmio": "Grêmio", "Inter": "Internacional"}
INICIO, FIM = "2016-01-01", "2026-12-31"


def valor_mi(txt):
    """'€1.50mi' -> 1.5 ; '€905mil' -> 0.905 ; outros -> None."""
    m = re.search(r"€\s*([\d.,]+)\s*(mil|mi)", txt or "")
    if not m:
        return None
    n = float(m.group(1).replace(",", "."))
    return round(n if m.group(2) == "mi" else n / 1000, 3)


def limpo(txt):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", txt or "")).strip()


def tipo_chegada(txt):
    t = (txt or "").lower()
    if "fim do empr" in t:
        return "retorno_emprestimo"
    if "valor de empr" in t:
        return "emprestimo_pago"
    if "empr" in t:
        return "emprestimo"
    if "custo zero" in t:
        return "livre"
    if "€" in t:
        return "compra"
    return "nao_informado"


def janela(data):
    mes = int(data[5:7])
    if mes <= 4:
        return "inicio_de_ano (jan-abr)"
    if 6 <= mes <= 9:
        return "meio_de_ano (jun-set)"
    return "fora_de_janela"


def classificar(data, primeiro_jogo, antes, clube_tm):
    """reforço novo / efetivação (estava emprestado e foi comprado) / retorno (segunda passagem).

    Só olha para quem já tinha jogo pelo clube mais de 20 dias antes da chegada registrada.
    As estatísticas desses dois últimos grupos somam todas as passagens."""
    from datetime import date
    if not primeiro_jogo or (date.fromisoformat(data) - date.fromisoformat(primeiro_jogo)).days <= 20:
        return "reforço novo"
    ult = antes[-1] if antes else None
    if ult and (ult[2] == clube_tm or (ult[1] == clube_tm and "empr" in ult[3].lower()
                                         and (date.fromisoformat(data) - date.fromisoformat(ult[0])).days <= 45)):
        return "efetivação (já estava no clube)"
    return "retorno (segunda passagem)"


# chegadas da página de transferências (a última versão coletada vale)
chegadas = {}
for c in bruto["chegadas"]:
    chegadas[(c["pid"], c["cid"], c["temporada"], c["valor"])] = c

linhas = []
for c in chegadas.values():
    if "fim do empr" in c["valor"].lower():
        continue
    if re.search(r"Gr[eê]mio|Internacional", c["origem"]):
        continue  # base do próprio clube
    clube_tm = NOME_TM[c["clube"]]
    hist = sorted(bruto["hist"].get(c["pid"], []))  # [data, de, para, valor, valor_mercado]
    # a transferência PARA o clube dentro da temporada (jul/temporada a jun/temporada+1)
    ini, fim = f"{c['temporada']}-06-01", f"{c['temporada'] + 1}-06-30"
    cand = [t for t in hist if t[2] == clube_tm and ini <= t[0] <= fim]
    if not cand:
        cand = [t for t in hist if t[2] == clube_tm]
    if not cand:
        continue
    chegada = min(cand, key=lambda t: abs(int(t[0][:4]) - c["temporada"]))
    data = chegada[0]
    if not (INICIO <= data <= FIM):
        continue
    saida = next((t for t in hist if t[0] > data and t[1] == clube_tm), None)
    st = bruto["stats"].get(f"{c['pid']}-{c['cid']}", {})
    situacao = classificar(data, st.get("primeiro", ""), [t for t in hist if t[0] < data], clube_tm)
    linhas.append({
        "clube": c["clube"],
        "jogador": c["jogador"],
        "posicao": c["posicao"],
        "nacionalidade": c["nat"].split("/")[0] if c["nat"] else "",
        "outras_nacionalidades": "/".join(c["nat"].split("/")[1:]),
        "idade_na_chegada": c["idade"],
        "data_chegada": data,
        "ano": data[:4],
        "janela": janela(data),
        "clube_origem": chegada[1],
        "tipo_chegada": tipo_chegada(c["valor"]),
        "situacao": situacao,
        "valor_pago_eur_mi": valor_mi(c["valor"]),
        "valor_pago_texto": limpo(c["valor"]),
        "valor_mercado_na_chegada": chegada[4],
        "jogos": st.get("jogos", ""),
        "titular": st.get("titular", ""),
        "minutos": st.get("min", ""),
        "gols": st.get("gols", ""),
        "assistencias": st.get("assist", ""),
        "primeiro_jogo": st.get("primeiro", ""),
        "ultimo_jogo": st.get("ultimo", ""),
        "data_saida": saida[0] if saida else "",
        "destino": saida[2] if saida else "(no clube)",
        "valor_saida_texto": limpo(saida[3]) if saida else "",
        "valor_saida_eur_mi": valor_mi(saida[3]) if saida else None,
        "opiniao_publica": "",
        "tm_id": c["pid"],
    })

# a mesma chegada pode aparecer em duas temporadas (empréstimo e compra) -> uma linha por (jogador, clube, data)
unicas = {}
for l in linhas:
    unicas[(l["tm_id"], l["clube"], l["data_chegada"])] = l
linhas = sorted(unicas.values(), key=lambda l: (l["clube"], l["data_chegada"], l["jogador"]))

(RAIZ / "dados").mkdir(exist_ok=True)
with open(RAIZ / "dados" / "reforcos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)

from collections import Counter
print(len(linhas), "reforços")
print(Counter(l["clube"] for l in linhas))
print(Counter((l["clube"], l["tipo_chegada"]) for l in linhas))
