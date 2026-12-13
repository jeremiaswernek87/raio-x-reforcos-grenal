#!/usr/bin/env python3
"""Encaixa cada reforço no projeto esportivo (diretor executivo) em que chegou.

Lista de diretores passada pelo Jeremias em 13/12/2026 (mês de entrada e de saída).
Quando a chegada cai no mês em que um diretor sai e outro entra, vai para quem entra
e a linha ganha a marca "mês de troca" para conferência.
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# (clube, diretor, (ano, mês) de início, (ano, mês) de fim) — fim inclusivo
DIRETORES = [
    ("Inter", "Jorge Macedo (1ª passagem)", (2014, 1), (2016, 2)),
    ("Inter", "Sem diretor informado", (2016, 3), (2016, 7)),
    ("Inter", "Newton Drummond", (2016, 8), (2016, 12)),
    ("Inter", "Jorge Macedo (2ª passagem)", (2017, 1), (2018, 5)),
    ("Inter", "Rodrigo Caetano", (2018, 5), (2020, 12)),
    ("Inter", "Paulo Bracks", (2021, 1), (2022, 3)),
    ("Inter", "William Thomas", (2022, 4), (2023, 5)),
    ("Inter", "Cargo vago (Magrão + Deive Bandeira)", (2023, 5), (2024, 8)),
    ("Inter", "André Mazzuco", (2024, 8), (2025, 12)),
    ("Inter", "Fabinho Soldado", (2026, 1), (2026, 12)),
    ("Grêmio", "Rui Costa", (2010, 1), (2016, 5)),
    ("Grêmio", "Júnior Chavare", (2016, 5), (2016, 9)),
    ("Grêmio", "Cargo vago (set/2016–mar/2017)", (2016, 9), (2017, 3)),
    ("Grêmio", "André Zanotta", (2017, 3), (2018, 12)),
    ("Grêmio", "Klauss Camara", (2019, 1), (2020, 9)),
    ("Grêmio", "Cargo vago (set/2020–jun/2021)", (2020, 9), (2021, 6)),
    ("Grêmio", "Diego Cerri", (2021, 6), (2022, 12)),
    ("Grêmio", "Luis Vagner Vivian", (2023, 1), (2025, 12)),
    ("Grêmio", "Paulo Pelaipe", (2026, 1), (2026, 12)),
]


def m(ym):
    return ym[0] * 12 + ym[1]


arq = RAIZ / "dados" / "reforcos.csv"
linhas = list(csv.DictReader(open(arq, encoding="utf-8")))
for l in linhas:
    ym = m((int(l["data_chegada"][:4]), int(l["data_chegada"][5:7])))
    achados = [d for d in DIRETORES if d[0] == l["clube"] and m(d[2]) <= ym <= m(d[3])]
    l["diretor_executivo"] = achados[-1][1] if achados else ""
    l["diretor_mes_de_troca"] = "sim" if len(achados) > 1 else ""

campos = list(linhas[0].keys())
with open(arq, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=campos)
    w.writeheader()
    w.writerows(linhas)

with open(RAIZ / "dados" / "diretores.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["clube", "diretor_executivo", "inicio", "fim"])
    for c, n, a, b in DIRETORES:
        w.writerow([c, n, f"{a[0]}-{a[1]:02d}", f"{b[0]}-{b[1]:02d}"])

from collections import Counter
print(Counter((l["clube"], l["diretor_executivo"]) for l in linhas))
print("sem diretor:", [l["jogador"] for l in linhas if not l["diretor_executivo"]])
print("mês de troca:", [(l["clube"], l["jogador"], l["data_chegada"], l["diretor_executivo"]) for l in linhas if l["diretor_mes_de_troca"]])
