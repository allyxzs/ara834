<p align="center">
  <img src="assets/logo.svg" width="180" alt="Folha de jornal com infográfico de barras, tesoura e carimbo de aprovado">
</p>

<h1 align="center">ARA 834 — Infográficos</h1>

<p align="center"><em>Dados complexos virando imagem clara.</em></p>

<p align="center">
  <img src="assets/demo.gif" width="820" alt="As barras do infográfico crescendo na prova impressa até o carimbo de aprovado">
</p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Mesa de redação do ARA 834: prova do infográfico de bicicletas por bairro, tesoura, pote de cola, recortes e carimbo">
</p>

O **Infográficos** transforma dados JSON em imagem clara **100% na sua
máquina**: **barras**, **pictograma** (ícones com valor redondo por
ícone) ou **linha** em SVG 1200×800, com **checagens de clareza** de
editor — título direto, **fonte citada**, **escala honesta** (barra que
não começa no zero é erro, não estilo), categorias demais, unidade
ausente, rótulos repetidos — resumidas numa **nota de 0 a 100**.
Python só com biblioteca padrão, zero dependências, sem nuvem, sem
conta, sem telemetria.

É o agente **834** da família ARA, na leva **8xx Criação &amp; Mídia**.

## A pauta de demonstração

`./bin/ara834 demo` monta **"Bicicletas compartilhadas por bairro"** na
cidade fictícia de Vila Clara. Valores conferidos, sempre os mesmos em
qualquer máquina:

| Bairro | Bicicletas | Participação |
|---|---|---|
| Centro | 420 | 27,5% |
| Universidade | 355 | 23,2% |
| Porto | 290 | 19,0% |
| Jardim Alto | 210 | 13,7% |
| Vila Operária | 165 | 10,8% |
| Parque Novo | 90 | 5,9% |

- **Total 1.530**, média 255 por bairro — e **nota de clareza 100/100**:
  título de 4 palavras, fonte citada, escala a partir do zero, 6
  categorias.
- No **pictograma**, cada bicicleta vale **50 bicicletas** e as fileiras
  ficam com 8, 7, 6, 4, 3 e 2 ícones; o arredondamento (o Centro vira
  400 representados) é declarado na checagem, não escondido.
- Tire a fonte ou corte a escala em 80 e a nota cai para 50/100, com os
  dois erros nomeados — é o editor riscando a prova.

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Infográfico de barras das bicicletas compartilhadas por bairro, gerado pelo próprio código">
</p>

## Como rodar

Só Python 3.10+ da biblioteca padrão — nenhuma dependência.

```bash
./bin/ara834 demo                                     # a pauta fictícia, conferida
./bin/ara834 serve                                    # mesa de redação em http://127.0.0.1:8340/
./bin/ara834 checar exemplo/dados-bicicletas.json     # checagens de clareza
./bin/ara834 gerar exemplo/dados-bicicletas.json --svg infografico.svg
./bin/ara834 gerar --tipo pictograma exemplo/dados-bicicletas.json --svg pictograma.svg
./bin/ara834 gerar --tipo linha exemplo/dados-bicicletas.json --svg linha.svg
./bin/ara834 grafico assets/grafico.svg
make check                                            # testes + gráfico byte a byte
```

Sem arquivo, `gerar` e `checar` usam a demo. O formato dos seus dados é
o de `exemplo/dados-bicicletas.json`: título, subtítulo, fonte,
unidade, tipo (`barras`, `pictograma` ou `linha`), `escalaMin` e
`series` de `{rotulo, valor}`.

## A mesa de redação (interface web)

`serve` abre a **mesa de redação**: madeira gasta com marca de copo, a
**prova impressa** do infográfico com marcas de corte, **tesoura**,
**pote de cola branca** e recortes com as regras da casa ("número sem
fonte não sai na página"). Na **pauta** em papel pautado você edita
título, fonte, unidade, escala e os dados linha a linha, troca a forma
entre barras, pictograma e linha, e o botão **"Cortar, colar e tirar a
prova"** devolve a prova nova com a **revisão do editor** — e o
**carimbo** de APROVADO ou REVISAR conforme as checagens. Tudo em
`127.0.0.1:8340`, sem rede externa.

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara834","porta":8340}` |
| `GET /api/demo` | dados da demo com estatísticas, checagens e nota |
| `GET /api/infografico.svg` | SVG do infográfico da demo |
| `POST /api/infografico` | seus dados em JSON → SVG, checagens, nota e estatísticas |

## Testes

```bash
python3 -m unittest discover -s tests -v   # ou: make test
```

22 testes cobrem validação dos dados, estatísticas e participações,
valor por ícone e arredondamento do pictograma, checagens de clareza
(fonte, escala cortada, rótulos, categorias), os três SVG
determinísticos com texto escapado, demo, CLI e servidor (health,
página, demo, POST e erro 400).

## Privacidade e honestidade gráfica

Nada sai da máquina: sem conta, sem telemetria, sem CDN — o servidor
escuta só em `127.0.0.1`. E o recado da redação: infográfico bonito com
escala cortada continua sendo **número torto**; a checagem existe para
a imagem clara não virar imagem convincente demais. Confira a fonte
antes de publicar — a ferramenta confere a forma, a verdade do dado é
sua.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
