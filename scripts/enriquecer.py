#!/usr/bin/env python3
"""Acrescenta à lista de reforços: estatísticas por passagem, liga/país de origem e conquistas.

Lê:  dados/reforcos.csv, bruto/raio_x_grenal_v3.json (coleta Transfermarkt de 13/12/2026)
Gera: dados/reforcos.csv (colunas atualizadas/novas)
      dados/temporadas.csv  (uma linha por reforço x temporada: jogos, titular, minutos, gols, assist.)
      dados/titulos_clube.csv (títulos de cada clube por temporada, a partir das conquistas dos jogadores)

Estatísticas: só jogos oficiais entre a chegada e a saída (ou a chegada seguinte do mesmo jogador).
Conquistas: títulos com o clube cuja temporada cai entre o ano da chegada e o ano da saída.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
v3 = json.loads((RAIZ / "bruto" / "raio_x_grenal_v3.json").read_text(encoding="utf-8"))
linhas = list(csv.DictReader(open(RAIZ / "dados" / "reforcos.csv", encoding="utf-8")))
CID = {"Grêmio": "210", "Inter": "6600"}
NOME_TM = {"Grêmio": "Grêmio FBPA", "Inter": "SC Internacional"}
PREMIO = re.compile(r"Futebolista|artilheiro|melhor|seleção|Bola de", re.I)

# identidades trocadas por homônimos (conferidas à mão): fonte -> jogadores
TROCADOS = {"ogol": {"Éverton", "Guilherme", "Silva", "Fabrício"}, "SofaScore": {"Fabrício"}}


def ano_temporada(txt):
    """'16/17' -> 2017 (competições de ano civil no TM); '2016' -> 2016."""
    m = re.fullmatch(r"(\d{2})/(\d{2})", txt.strip())
    if m:
        return 2000 + int(m.group(2))
    m = re.search(r"\d{4}", txt)
    return int(m.group()) if m else None


def titulo_limpo(h):
    return re.sub(r"^\d+x\s+", "", h).strip()


# títulos de cada clube por temporada (união das conquistas dos jogadores)
titulos_clube = defaultdict(set)
for pid, ts in v3["tit"].items():
    for h, temp, clube in ts:
        if "Todos os títulos" in h or PREMIO.search(h):
            continue
        for c, nome in NOME_TM.items():
            if clube.strip() == nome:
                a = ano_temporada(temp)
                if a and 2016 <= a <= 2026:
                    titulos_clube[(c, a)].add(titulo_limpo(h))

temporadas = []
for i, l in enumerate(linhas):
    cid = CID[l["clube"]]
    st = v3["st"].get(str(i), {"t": [0, 0, 0, 0, 0], "por": {}})
    j, tit, mins, g, a = st["t"]
    l.update({"jogos": j, "titular": tit, "minutos": mins, "gols": g, "assistencias": a})
    for temp, v in sorted(st["por"].items()):
        temporadas.append({"linha": i, "clube": l["clube"], "jogador": l["jogador"], "tm_id": l["tm_id"],
                           "temporada": temp, "jogos": v[0], "titular": v[1], "minutos": v[2],
                           "gols": v[3], "assistencias": v[4]})
    # origem: a temporada de transferência que contém a chegada
    ano = int(l["data_chegada"][:4])
    mes = int(l["data_chegada"][5:7])
    temp_tm = ano if mes >= 6 else ano - 1
    o = v3["orig"].get(f"{l['tm_id']}-{cid}-{temp_tm}") or v3["orig"].get(f"{l['tm_id']}-{cid}-{temp_tm - 1}") or ["", "", ""]
    liga, pais = o[1], o[2]
    if "Sub-" in liga or "Sub " in liga or "U20" in liga or "B " in liga[:2]:
        liga_rot = f"{liga} ({pais})"
    else:
        liga_rot = f"{liga} ({pais})" if liga else (f"sem liga informada ({pais})" if pais else "")
    l["liga_origem"] = liga_rot
    l["pais_origem"] = pais
    l["origem_exterior"] = "sim" if pais and pais != "Brasil" else ("não" if pais else "")
    l["estrangeiro"] = "sim" if l["nacionalidade"] and l["nacionalidade"] != "Brasil" else "não"
    # conquistas no período
    fim = int((l["data_saida"] or "2026-12-31")[:4])
    nome = NOME_TM[l["clube"]]
    conq, premios = [], []
    for h, temp, clube in v3["tit"].get(l["tm_id"], []):
        if "Todos os títulos" in h or clube.strip() != nome:
            continue
        a_ = ano_temporada(temp)
        if not a_ or not (ano <= a_ <= fim):
            continue
        item = f"{titulo_limpo(h)} {a_}"
        (premios if PREMIO.search(h) else conq).append(item)
    l["titulos"] = "; ".join(sorted(set(conq), key=lambda x: x[-4:]))
    l["n_titulos"] = len(set(conq))
    l["premios_individuais"] = "; ".join(sorted(set(premios)))
    l["trocado_ogol"] = "sim" if l["jogador"] in TROCADOS["ogol"] else ""
    l["trocado_sofascore"] = "sim" if l["jogador"] in TROCADOS["SofaScore"] else ""

campos = list(linhas[0].keys())
with open(RAIZ / "dados" / "reforcos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=campos)
    w.writeheader()
    w.writerows(linhas)
with open(RAIZ / "dados" / "temporadas.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(temporadas[0].keys()))
    w.writeheader()
    w.writerows(temporadas)
with open(RAIZ / "dados" / "titulos_clube.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["clube", "temporada", "titulos"])
    for (c, a), ts in sorted(titulos_clube.items()):
        w.writerow([c, a, "; ".join(sorted(ts))])

print(len(linhas), "reforços;", len(temporadas), "linhas reforço x temporada")
for (c, a), ts in sorted(titulos_clube.items()):
    print(c, a, sorted(ts))
