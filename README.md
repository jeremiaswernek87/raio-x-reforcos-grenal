# Raio-X dos reforços Grenal 2016–2026

Todas as chegadas de Grêmio e Inter de 1º de janeiro de 2016 até o fechamento da janela de 2026. O objetivo é achar padrões por nacionalidade, período do ano × dinheiro investido, faixa etária, origem, tipo de negociação, projeto esportivo (diretor executivo) e retorno técnico e financeiro.

Projeto de Jeremias Wernek ([YouTube](https://youtube.com/jeremiaswernek) · [Instagram](https://instagram.com/jeremiaswernek)).

## O que tem aqui

```
dados/
  reforcos_cruzado.csv            base principal: 319 chegadas, uma linha por passagem (72 colunas)
  reforcos.csv                    mesma base, só com as colunas do Transfermarkt + enriquecimentos
  temporadas.csv                  cada reforço × temporada: jogos, titular, minutos, gols, assistências
  titulos_clube.csv               títulos de cada clube por temporada
  diretores.csv                   diretores executivos com mês de entrada e saída
  reforcos_grenal_2016_2026.xlsx  planilha pronta (abas Reforços, Por temporada, Títulos do clube, Diretores, Como ler)
painel/
  reforcos_painel.csv             recorte da base com as colunas que o site usa
  diretores.csv                   diretores com o período escrito ("mai/2018 – dez/2020")
  titulos_clube.csv               cópia para o site
scripts/                          o passo a passo que gera tudo a partir de bruto/
bruto/                            coletas originais (JSON). Fica fora do repositório público (.gitignore)
```

## Como os dados foram montados

| Etapa | Script | O que faz |
|---|---|---|
| 1 | `montar_reforcos.py` | Lê as páginas de transferências do Transfermarkt (Grêmio = 210, Inter = 6600, temporadas 2015/16 a 2026). Tira fim de empréstimo e jogador da base. Classifica cada chegada em reforço novo, retorno ou efetivação, o tipo (compra, empréstimo, empréstimo pago, livre, não informado) e a janela (jan–abr, jun–set, fora). |
| 2 | `enriquecer.py` | Estatísticas **por passagem** (só jogos oficiais entre a chegada e a saída), liga e país de origem, títulos conquistados com o clube na passagem. Gera `temporadas.csv` e `titulos_clube.csv`. |
| 3 | `atribuir_diretor.py` | Encaixa cada chegada no diretor executivo do clube naquele mês. No mês de troca, conta para quem entrou e marca `diretor_mes_de_troca = sim`. |
| 4 | `cruzar_fontes.py` | Cruza com SofaScore, WhoScored e ogol: passes-chave, nota, jogos e gols de outras fontes, lesões na passagem. Aponta divergências na coluna `divergencias`. |
| 5 | `gerar_planilha.py` | Monta o `.xlsx`. |
| 6 | `gerar_painel_csv.py` | Monta `painel/reforcos_painel.csv` para o site. |

Para refazer tudo:

```
python3 scripts/montar_reforcos.py
python3 scripts/enriquecer.py
python3 scripts/atribuir_diretor.py
python3 scripts/cruzar_fontes.py
python3 scripts/gerar_planilha.py
python3 scripts/gerar_painel_csv.py
```

Só usa a biblioteca padrão do Python, mais `openpyxl` para a planilha.

## Fontes e critérios

- **Transfermarkt** é a base: chegadas, datas, clube de origem, valores, estatísticas jogo a jogo, lesões e títulos.
- **SofaScore e WhoScored**: passes-chave, nota média, jogos e minutos (amistosos excluídos).
- **ogol**: conferência de jogos, gols, data de nascimento e nacionalidade.
- **Preço noticiado**: valor de transferência registrado no Transfermarkt, em milhões de euros. Empréstimos e chegadas livres em geral não têm valor.
- **Estrangeiro**: nacionalidade principal diferente da brasileira.
- **Passes-chave** ficam em branco quando a fonte não tem o dado.
- **Prêmios individuais**: o Transfermarkt quase não registra. Lacuna conhecida.
- **Homônimos**: os dados de Éverton, Guilherme, Silva e Fabrício no ogol e de Fabrício no SofaScore eram de outros jogadores e foram descartados.
- **Divergências**: 26 linhas têm diferença entre Transfermarkt e ogol, quase todas em número de jogos. A contagem principal segue o Transfermarkt.

## Diretores executivos (projetos esportivos)

| Inter | Período | Grêmio | Período |
|---|---|---|---|
| Jorge Macedo | jan/2014 – fev/2016 | Rui Costa | até mai/2016 |
| *sem diretor informado* | mar/2016 – jul/2016 | Júnior Chavare | mai/2016 – set/2016 |
| Newton Drummond | ago/2016 – dez/2016 | *cargo vago* | set/2016 – mar/2017 |
| Jorge Macedo | jan/2017 – mai/2018 | André Zanotta | mar/2017 – dez/2018 |
| Rodrigo Caetano | mai/2018 – dez/2020 | Klauss Camara | jan/2019 – set/2020 |
| Paulo Bracks | jan/2021 – mar/2022 | *cargo vago* | set/2020 – jun/2021 |
| William Thomas | abr/2022 – mai/2023 | Diego Cerri | jun/2021 – dez/2022 |
| *cargo vago* (Magrão + Deive Bandeira) | mai/2023 – ago/2024 | Luis Vagner Vivian | jan/2023 – dez/2025 |
| André Mazzuco | ago/2024 – dez/2025 | Paulo Pelaipe | jan/2026 – atual |
| Fabinho Soldado | jan/2026 – dez/2026 | | |

## O site

Página única em HTML (`index.html` na raiz), publicada no GitHub Pages, que lê os CSVs de `painel/` e deixa filtrar por:

- clube e intervalo de temporadas
- diretor executivo (projeto esportivo)
- nacionalidade e estrangeiro/brasileiro
- liga de origem
- tipo de negociação
- faixa de preço noticiado
- janela de contratação
- situação (reforço novo, retorno, efetivação)
- campanhas (ganhou ou não título no clube)

Mostra: números do recorte, gráfico por temporada (reforços, estrangeiros ou investimento), barras por janela, tipo, liga e nacionalidade, tabela por diretor, títulos por temporada e a lista de jogadores ordenável. Tem botão "Baixe a imagem" para gerar card dos gráficos para redes sociais.

## Uso

Dados reunidos para análise jornalística. Cite "Raio-X dos reforços Grenal, Jeremias Wernek, com dados do Transfermarkt" ao reutilizar.
