#!/usr/bin/env python3
"""Cruza a lista de reforços (Transfermarkt) com SofaScore, WhoScored, ogol e o histórico de lesões.

Lê:  dados/reforcos.csv
     bruto/sofascore_grenal.json, bruto/whoscored_grenal.json, bruto/ogol_grenal.json, bruto/lesoes_grenal.json
Gera: dados/reforcos_cruzado.csv

Chave de cada jogador nas coletas: ID do Transfermarkt + clube (G ou I).
SofaScore, WhoScored e ogol contam só as temporadas entre a chegada e a saída.
O Transfermarkt soma todas as passagens do jogador pelo clube.
"""
import csv
import json
import re
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "bruto"
HOJE = date(2026, 12, 10)


def carregar(nome):
    p = BRUTO / nome
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


SF = carregar("sofascore_grenal.json")
SF = SF.get("r", SF)
WS = carregar("whoscored_grenal.json")
OG = carregar("ogol_grenal.json")
LES = carregar("lesoes_grenal.json")

PAISES = {  # SofaScore (inglês) -> Transfermarkt (português)
    "Brazil": "Brasil", "Argentina": "Argentina", "Uruguay": "Uruguai", "Colombia": "Colômbia",
    "Chile": "Chile", "Paraguay": "Paraguai", "Peru": "Peru", "Ecuador": "Equador", "Venezuela": "Venezuela",
    "Bolivia": "Bolívia", "Denmark": "Dinamarca", "Ghana": "Gana", "Croatia": "Croácia", "Spain": "Espanha",
    "Portugal": "Portugal", "Italy": "Itália", "Sweden": "Suécia", "Mexico": "México", "Cape Verde": "Cabo Verde",
}


def norm_pais(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()
    return {"italia": "italia", "peru": "peru"}.get(s, s)


def br(s):
    try:
        return datetime.strptime(s.strip(), "%d/%m/%Y").date()
    except (ValueError, AttributeError):
        return None


def soma(vals):
    v = [x for x in vals if isinstance(x, (int, float))]
    return sum(v) if v else None


def media_ponderada(pares):
    p = [(n, j) for n, j in pares if isinstance(n, (int, float)) and isinstance(j, (int, float)) and j]
    if not p:
        return None
    return round(sum(n * j for n, j in p) / sum(j for _, j in p), 2)


def numero(txt):
    m = re.search(r"\d+", str(txt or ""))
    return int(m.group()) if m else None


linhas = list(csv.DictReader(open(RAIZ / "dados" / "reforcos.csv", encoding="utf-8")))
saida = []
for l in linhas:
    c = "G" if l["clube"] == "Grêmio" else "I"
    chave = l["tm_id"] + c
    ini = date.fromisoformat(l["data_chegada"])
    fim = date.fromisoformat(l["data_saida"]) if l["data_saida"] else HOJE
    novo = dict(l)

    # participação direta em gols (Transfermarkt)
    g, a, j = (numero(l[k]) for k in ("gols", "assistencias", "jogos"))
    novo["ga"] = (g or 0) + (a or 0) if g is not None else ""
    novo["ga_por_jogo"] = round(((g or 0) + (a or 0)) / j, 2) if j else ""

    # SofaScore: [competição, temporada, jogos, titular, minutos, gols, assist, passes-chave, nota]
    sf = {} if l.get("trocado_sofascore") else (SF.get(chave) or {})
    if sf and not sf.get("nada"):
        ls = [x for x in sf.get("l", []) if not re.search(r"Friendl|Amistos", x[0])]
        novo.update({
            "sf_jogos": soma(x[2] for x in ls), "sf_titular": soma(x[3] for x in ls),
            "sf_minutos": soma(x[4] for x in ls), "sf_gols": soma(x[5] for x in ls),
            "sf_assist": soma(x[6] for x in ls), "sf_passes_chave": soma(x[7] for x in ls),
            "sf_nota": media_ponderada((x[8], x[2]) for x in ls),
            "sf_competicoes": len(ls), "sf_pais": PAISES.get(sf.get("pais"), sf.get("pais") or ""),
            "sf_nascimento": date.fromtimestamp(sf["nasc"]).isoformat() if sf.get("nasc") else "",
        })
        pc_cobertos = [x for x in ls if x[7] is not None]
        novo["sf_jogos_com_passes_chave"] = soma(x[2] for x in pc_cobertos)
    # WhoScored: [campeonato, temporada, titular, entrou, minutos, gols, assist, passes-chave, nota]
    ws = WS.get(chave) or {}
    if ws and not ws.get("nada"):
        ls = ws.get("l", [])
        novo.update({
            "ws_jogos": soma((x[2] or 0) + (x[3] or 0) for x in ls), "ws_titular": soma(x[2] for x in ls),
            "ws_minutos": soma(x[4] for x in ls), "ws_gols": soma(x[5] for x in ls),
            "ws_assist": soma(x[6] for x in ls), "ws_passes_chave": soma(x[7] for x in ls),
            "ws_nota": media_ponderada((x[8], (x[2] or 0) + (x[3] or 0)) for x in ls),
            "ws_campeonatos": "; ".join(sorted({f"{x[0]} {x[1]}" for x in ls})),
        })
    # ogol: linhas [temporada, jogos, gols, assist] do clube; bio com datas de transferência
    og = {} if l.get("trocado_ogol") else (OG.get(chave) or {})
    if og and not og.get("nada"):
        anos = range(ini.year, fim.year + 1)
        ls = [x for x in og.get("linhas", []) if (m := re.search(r"\d{4}", x[0])) and int(m.group()) in anos]
        novo.update({"og_jogos": soma(numero(x[1]) for x in ls), "og_gols": soma(numero(x[2]) for x in ls),
                     "og_assist": soma(numero(x[3]) for x in ls)})
        bio = og.get("bio", "")
        m = re.search(r"Data de Nascimento(\d{4}-\d{2}-\d{2})", bio)
        novo["og_nascimento"] = m.group(1) if m else ""
        m = re.search(r"Nacionalidade / Dupla Nacionalidade(.+?)Pa[ií]s de Nascimento", bio)
        novo["og_nacionalidade"] = m.group(1) if m else ""
        novo["og_url"] = "https://www.ogol.com.br" + og.get("url", "")

    # lesões no período (Transfermarkt): [temporada, lesão, de, até, dias, jogos perdidos]
    les = [x for x in LES.get(l["tm_id"], []) if len(x) >= 6 and br(x[2]) and ini <= br(x[2]) <= fim]
    novo["lesoes"] = len(les)
    novo["dias_lesionado"] = sum(numero(x[4]) or 0 for x in les)
    novo["jogos_perdidos_lesao"] = sum(numero(x[5]) or 0 for x in les)
    maior = max(les, key=lambda x: numero(x[4]) or 0) if les else None
    novo["maior_lesao"] = f"{maior[1]} ({maior[4]})" if maior else ""

    # divergências entre fontes
    alertas = []
    todas = [norm_pais(x) for x in [l["nacionalidade"]] + l["outras_nacionalidades"].split("/")]
    if novo.get("sf_pais") and l["nacionalidade"] and norm_pais(novo["sf_pais"]) not in todas:
        alertas.append(f"nacionalidade: TM {l['nacionalidade']} x SofaScore {novo['sf_pais']}")
    if novo.get("sf_nascimento") and l["idade_na_chegada"]:
        n = date.fromisoformat(novo["sf_nascimento"])
        idade = ini.year - n.year - ((ini.month, ini.day) < (n.month, n.day))
        novo["idade_calc_sofascore"] = idade
        if abs(idade - int(l["idade_na_chegada"])) > 1:
            alertas.append(f"idade: TM {l['idade_na_chegada']} x SofaScore {idade}")
    if novo.get("og_nascimento") and l["idade_na_chegada"]:
        n = date.fromisoformat(novo["og_nascimento"])
        idade = ini.year - n.year - ((ini.month, ini.day) < (n.month, n.day))
        if abs(idade - int(l["idade_na_chegada"])) > 1:
            alertas.append(f"idade: TM {l['idade_na_chegada']} x ogol {idade}")
    if novo.get("og_nacionalidade") and l["nacionalidade"] and \
            norm_pais(l["nacionalidade"]) not in norm_pais(novo["og_nacionalidade"]):
        alertas.append(f"nacionalidade: TM {l['nacionalidade']} x ogol {novo['og_nacionalidade']}")
    if novo.get("og_jogos") and j and abs(novo["og_jogos"] - j) > max(3, 0.15 * j):
        alertas.append(f"jogos: TM {j} x ogol {novo['og_jogos']}")
    if novo.get("og_gols") is not None and g is not None and abs(novo["og_gols"] - g) > 2:
        alertas.append(f"gols: TM {g} x ogol {novo['og_gols']}")
    fontes = ["Transfermarkt"] + [n for n, k in (("SofaScore", "sf_jogos"), ("WhoScored", "ws_jogos"), ("ogol", "og_jogos"))
                                  if novo.get(k) is not None]
    novo["fontes"] = ", ".join(fontes)
    novo["divergencias"] = "; ".join(alertas)
    saida.append(novo)

campos = list(dict.fromkeys(k for s in saida for k in s))
with open(RAIZ / "dados" / "reforcos_cruzado.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=campos)
    w.writeheader()
    w.writerows(saida)

from collections import Counter
print(len(saida), "linhas")
print("fontes:", Counter(len(s["fontes"].split(", ")) for s in saida))
print("com divergência:", sum(1 for s in saida if s["divergencias"]))
