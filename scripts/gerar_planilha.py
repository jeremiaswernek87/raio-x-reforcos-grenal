#!/usr/bin/env python3
"""Gera dados/reforcos_grenal_2016_2026.xlsx a partir de dados/reforcos_cruzado.csv (para conferência)."""
import csv
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parent.parent
linhas = list(csv.DictReader(open(RAIZ / "dados" / "reforcos_cruzado.csv", encoding="utf-8")))

COLS = [
    ("clube", "Clube"), ("jogador", "Jogador"), ("data_chegada", "Chegada"), ("janela", "Janela"), ("diretor_executivo", "Diretor executivo"), ("diretor_mes_de_troca", "Chegou no mês de troca?"),
    ("tipo_chegada", "Tipo"), ("situacao", "Situação"), ("valor_pago_eur_mi", "Pago (€ mi)"),
    ("idade_na_chegada", "Idade"), ("nacionalidade", "Nacionalidade"), ("posicao", "Posição"),
    ("clube_origem", "Veio de"), ("liga_origem", "Liga de origem"), ("pais_origem", "País de origem"), ("estrangeiro", "Estrangeiro?"), ("jogos", "Jogos"), ("gols", "Gols"), ("assistencias", "Assist."),
    ("ga", "G+A"), ("ga_por_jogo", "G+A por jogo"), ("minutos", "Minutos"), ("titular", "Jogos como titular"),
    ("sf_passes_chave", "Passes-chave (SofaScore)"), ("sf_jogos_com_passes_chave", "Jogos com passes-chave medidos"),
    ("lesoes", "Lesões"), ("dias_lesionado", "Dias lesionado"), ("jogos_perdidos_lesao", "Jogos perdidos por lesão"),
    ("maior_lesao", "Maior lesão"), ("data_saida", "Saída"), ("destino", "Destino"),
    ("valor_saida_eur_mi", "Venda (€ mi)"), ("n_titulos", "Nº de títulos no período"), ("titulos", "Títulos no período"), ("premios_individuais", "Prêmios individuais (TM)"), ("divergencias", "Divergências entre fontes"), ("fontes", "Fontes"),
        ("sf_jogos", "SofaScore: jogos"), ("sf_titular", "SofaScore: titular"), ("sf_minutos", "SofaScore: minutos"),
    ("sf_gols", "SofaScore: gols"), ("sf_assist", "SofaScore: assist."), ("sf_nota", "SofaScore: nota"),
    ("ws_jogos", "WhoScored: jogos"), ("ws_titular", "WhoScored: titular"), ("ws_minutos", "WhoScored: minutos"),
    ("ws_gols", "WhoScored: gols"), ("ws_assist", "WhoScored: assist."), ("ws_passes_chave", "WhoScored: passes-chave"),
    ("ws_nota", "WhoScored: nota"), ("ws_campeonatos", "WhoScored: campeonatos"),
    ("og_jogos", "ogol: jogos"), ("og_gols", "ogol: gols"), ("og_assist", "ogol: assist."), ("og_nascimento", "ogol: nascimento"), ("og_nacionalidade", "ogol: nacionalidade"),
    ("valor_saida_texto", "Saída (texto TM)"), ("valor_pago_texto", "Chegada (texto TM)"),
    ("valor_mercado_na_chegada", "Valor de mercado na chegada"), ("outras_nacionalidades", "Outras nacionalidades"),
    ("primeiro_jogo", "1º jogo"), ("ultimo_jogo", "Último jogo"), ("tm_id", "ID Transfermarkt"), ("og_url", "Página no ogol"),
]
TIPOS = {"compra": "compra", "livre": "livre (sem custo)", "emprestimo": "empréstimo",
         "emprestimo_pago": "empréstimo pago", "nao_informado": "não informado"}
JANELAS = {"inicio_de_ano (jan-abr)": "início do ano (jan–abr)", "meio_de_ano (jun-set)": "meio do ano (jun–set)",
           "fora_de_janela": "fora de janela"}
DATAS = {"data_chegada", "data_saida", "primeiro_jogo", "ultimo_jogo", "og_nascimento"}
VALORES = {"valor_pago_eur_mi", "valor_saida_eur_mi", "ga_por_jogo", "sf_nota", "ws_nota"}
INTEIROS = {"n_titulos", "jogos", "gols", "assistencias", "minutos", "titular", "idade_na_chegada", "ga", "sf_passes_chave", "sf_jogos_com_passes_chave", "lesoes", "dias_lesionado", "jogos_perdidos_lesao", "sf_jogos", "sf_titular", "sf_minutos", "sf_gols", "sf_assist", "ws_jogos", "ws_titular", "ws_minutos", "ws_gols", "ws_assist", "ws_passes_chave", "og_jogos", "og_gols", "og_assist"}
LARGURAS = {"Jogador": 22, "Veio de": 20, "Destino": 20, "Saída (texto TM)": 24, "Chegada (texto TM)": 24,
            "Liga de origem": 26, "Diretor executivo": 30, "Títulos no período": 40, "Prêmios individuais (TM)": 30, "Divergências entre fontes": 40, "Maior lesão": 30, "Fontes": 34,
            "WhoScored: campeonatos": 40, "Página no ogol": 40, "Janela": 20, "Tipo": 16, "Situação": 30, "Nacionalidade": 14, "Posição": 16}

wb = Workbook()
ws = wb.active
ws.title = "Reforços"
ws.append([h for _, h in COLS])
for l in linhas:
    linha = []
    for k, _ in COLS:
        v = l.get(k, "")
        if k in DATAS:
            v = date.fromisoformat(v) if v else None
        elif k in VALORES:
            v = float(v) if v else None
        elif k in INTEIROS:
            v = int(float(v)) if v not in ("", None) else None
        elif k == "tipo_chegada":
            v = TIPOS.get(v, v)
        elif k == "janela":
            v = JANELAS.get(v, v)
        elif v == "":
            v = None
        linha.append(v)
    ws.append(linha)

for i, (k, h) in enumerate(COLS, 1):
    letra = get_column_letter(i)
    ws.column_dimensions[letra].width = LARGURAS.get(h, 12)
    fmt = "dd/mm/yyyy" if k in DATAS else "0.00" if k in VALORES else "#,##0" if k == "minutos" else None
    if fmt:
        for cel in ws[letra][1:]:
            cel.number_format = fmt
ws.freeze_panes = "C2"
tabela = Table(displayName="Reforcos", ref=f"A1:{get_column_letter(len(COLS))}{len(linhas) + 1}")
tabela.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
ws.add_table(tabela)

como = wb.create_sheet("Como ler")
for linha in [
    ["Raio-X dos reforços Grenal 2016–2026: lista inicial"],
    ["Fonte", "Transfermarkt (páginas de transferências, histórico de cada jogador e jogos), coletado em 10/12/2026; SofaScore, WhoScored, ogol e lesões em 10–11/12/2026"],
    ["Quem entra", "Toda chegada ao Grêmio ou ao Inter entre 01/01/2016 e 10/12/2026: compras, empréstimos e jogadores livres"],
    ["Quem fica de fora", "Retornos de empréstimo e jogadores promovidos da base do próprio clube"],
    ["Situação", "Reforço novo; efetivação (estava emprestado e foi comprado); retorno (segunda passagem pelo clube)"],
    ["Estatísticas", "Colunas principais (Jogos, Gols, Assist., Minutos, Titular) = Transfermarkt: todos os jogos oficiais pelo clube. Em efetivações e retornos, somam TODAS as passagens"],
    ["G+A", "Participação direta em gols = gols + assistências (Transfermarkt)"],
    ["Passes-chave", "SofaScore, só nas competições que ele cobre com estatística avançada (em geral Série A, Libertadores, Sul-Americana; parte do Gauchão a partir de 2023). Vazio = não medido. 'Jogos com passes-chave medidos' diz em quantos jogos o número se baseia"],
    ["SofaScore / WhoScored / ogol", "Contam só as temporadas entre a chegada e a saída, e só as competições que cada site cobre. WhoScored cobre basicamente Brasileirão e Libertadores, por isso tem menos jogos. ogol é a conferência mais próxima do Transfermarkt"],
    ["Por passagem", "Desde 13/12/2026, jogos, gols, assistências, minutos e titular contam só os jogos entre a chegada e a saída (ou a chegada seguinte do mesmo jogador). A aba 'Por temporada' abre esses números ano a ano"],
    ["Origem", "Liga e país do clube de onde o jogador veio, como o Transfermarkt registra a transferência"],
    ["Títulos", "Conquistas do jogador com o clube em temporadas entre a chegada e a saída (Transfermarkt). A aba 'Títulos do clube' junta os títulos de cada temporada. Prêmios individuais quase não aparecem no Transfermarkt"],
    ["Diretor executivo", "Projeto esportivo em que o reforço chegou, pela data de chegada e pela lista de diretores (mês de entrada e saída). Se a chegada cai no mês em que um sai e outro entra, conta para quem entra e a coluna seguinte marca 'sim'. Inter de mar a jul/2016: sem diretor informado na lista"],
    ["Lesões", "Histórico de lesões do Transfermarkt, só as que começaram entre a chegada e a saída"],
    ["Divergências", "Onde as fontes não batem: nacionalidade, idade na chegada (SofaScore e ogol), jogos e gols (ogol, só para reforços novos). Conferir caso a caso"],
    ["Sem dado", "Das 319 linhas, ficaram sem SofaScore 43 (nomes curtos ou homônimos), sem WhoScored 100 e sem ogol 207. O Transfermarkt cobre todas"],
    ["Janela", "Início do ano = jan a abr; meio do ano = jun a set; fora de janela = o resto"],
    ["Valores", "Em milhões de euros, como o Transfermarkt informa. Vazio = valor não divulgado"],
    ["Linha duplicada", "Quem chegou por empréstimo e depois foi comprado aparece duas vezes, uma por chegada"],
]:
    como.append(linha)
como["A1"].font = Font(bold=True, size=12)
como.column_dimensions["A"].width = 18
como.column_dimensions["B"].width = 100

temps = list(csv.DictReader(open(RAIZ / "dados" / "temporadas.csv", encoding="utf-8")))
pt = wb.create_sheet("Por temporada", 1)
pt.append(["Clube", "Jogador", "Temporada", "Jogos", "Titular", "Minutos", "Gols", "Assist.", "ID Transfermarkt"])
for x in temps:
    pt.append([x["clube"], x["jogador"], x["temporada"], int(x["jogos"]), int(x["titular"]), int(x["minutos"]),
               int(x["gols"]), int(x["assistencias"]), x["tm_id"]])
pt.freeze_panes = "C2"
for col, w in zip("ABCDEFGHI", (10, 24, 11, 8, 8, 9, 7, 8, 14)):
    pt.column_dimensions[col].width = w
tb = Table(displayName="PorTemporada", ref=f"A1:I{len(temps) + 1}")
tb.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
pt.add_table(tb)
tc = wb.create_sheet("Títulos do clube", 2)
tc.append(["Clube", "Temporada", "Títulos"])
for x in csv.reader(open(RAIZ / "dados" / "titulos_clube.csv", encoding="utf-8")):
    if x[0] != "clube":
        tc.append([x[0], int(x[1]), x[2]])
tc.column_dimensions["C"].width = 60
dr = wb.create_sheet("Diretores", 3)
dr.append(["Clube", "Diretor executivo", "Início", "Fim", "Reforços"])
cont = {}
for x in linhas:
    cont[(x["clube"], x["diretor_executivo"])] = cont.get((x["clube"], x["diretor_executivo"]), 0) + 1
for x in csv.reader(open(RAIZ / "dados" / "diretores.csv", encoding="utf-8")):
    if x[0] != "clube":
        dr.append([x[0], x[1], x[2], x[3], cont.get((x[0], x[1]), 0)])
dr.column_dimensions["B"].width = 38
wb.save(RAIZ / "dados" / "reforcos_grenal_2016_2026.xlsx")
print("ok", len(linhas))
