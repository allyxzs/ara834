"""Núcleo do ARA 834 Infográficos.

Dados JSON viram infográfico SVG (barras, pictograma ou linha) com
checagens de clareza: título, fonte, escala honesta e rótulos.
Determinístico, só biblioteca padrão, sem rede.
"""
import html
import math

TIPOS = ("barras", "pictograma", "linha")
CORES = ["#b3402a", "#1d6f5c", "#24507e", "#d98a1f", "#5c4a7d", "#7d8c2a",
         "#a03a5e", "#3a7d8c", "#8c5a2a", "#4a4a4a", "#2a7d4f", "#7d2a2a"]
PAPEL = "#f7f1de"
TINTA = "#22201b"
CINZA = "#6e675a"


class ErroDados(ValueError):
    pass


def _texto(valor, campo, obrigatorio=False):
    if valor is None:
        if obrigatorio:
            raise ErroDados(f"campo obrigatório ausente: {campo}")
        return ""
    if not isinstance(valor, str):
        raise ErroDados(f"campo {campo} deve ser texto")
    limpo = valor.strip()
    if obrigatorio and not limpo:
        raise ErroDados(f"campo obrigatório vazio: {campo}")
    return limpo


def dados_de_json(bruto):
    """Valida e normaliza os dados de um infográfico vindos de JSON."""
    if not isinstance(bruto, dict):
        raise ErroDados("dados devem ser um objeto JSON")
    tipo = str(bruto.get("tipo") or "barras").lower()
    if tipo not in TIPOS:
        raise ErroDados(f"tipo deve ser um de {', '.join(TIPOS)}")
    series_brutas = bruto.get("series")
    if not isinstance(series_brutas, list) or not series_brutas:
        raise ErroDados("series deve ser uma lista com pelo menos um item")
    if len(series_brutas) > 24:
        raise ErroDados("series com mais de 24 itens não vira infográfico, vira tabela")
    series = []
    for i, item in enumerate(series_brutas):
        if not isinstance(item, dict):
            raise ErroDados(f"series[{i}] deve ser um objeto com rotulo e valor")
        rotulo = _texto(item.get("rotulo"), f"series[{i}].rotulo", obrigatorio=True)
        valor = item.get("valor")
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ErroDados(f"series[{i}].valor deve ser número")
        if not math.isfinite(valor):
            raise ErroDados(f"series[{i}].valor deve ser finito")
        series.append({"rotulo": rotulo, "valor": float(valor)})
    escala_min = bruto.get("escalaMin", 0)
    if isinstance(escala_min, bool) or not isinstance(escala_min, (int, float)):
        raise ErroDados("escalaMin deve ser número")
    return {
        "titulo": _texto(bruto.get("titulo"), "titulo", obrigatorio=True),
        "subtitulo": _texto(bruto.get("subtitulo"), "subtitulo"),
        "fonte": _texto(bruto.get("fonte"), "fonte"),
        "unidade": _texto(bruto.get("unidade"), "unidade"),
        "tipo": tipo,
        "escalaMin": float(escala_min),
        "series": series,
    }


def estatisticas(dados):
    valores = [s["valor"] for s in dados["series"]]
    total = sum(valores)
    maior = max(dados["series"], key=lambda s: s["valor"])
    menor = min(dados["series"], key=lambda s: s["valor"])
    return {
        "total": round(total, 4),
        "media": round(total / len(valores), 4),
        "maior": {"rotulo": maior["rotulo"], "valor": maior["valor"]},
        "menor": {"rotulo": menor["rotulo"], "valor": menor["valor"]},
        "participacoes": [
            {"rotulo": s["rotulo"],
             "percentual": round(100 * s["valor"] / total, 1) if total else 0.0}
            for s in dados["series"]
        ],
    }


def _fmt(valor):
    """Número em pt-BR: milhar com ponto, decimal com vírgula."""
    if valor == int(valor):
        texto = f"{int(valor):,}".replace(",", ".")
    else:
        texto = f"{valor:,.1f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return texto


def valor_por_icone(maximo):
    """Valor redondo (1/2/5 × 10^k) para cada ícone do pictograma,
    de modo que a maior fileira tenha no máximo 20 ícones."""
    if maximo <= 0:
        return 1
    bruto = maximo / 20
    potencia = 10 ** math.floor(math.log10(bruto)) if bruto >= 1 else 1
    for passo in (1, 2, 5, 10):
        if passo * potencia >= bruto:
            return passo * potencia
    return 10 * potencia


def pictograma(dados):
    """Contagem de ícones por série e o erro do arredondamento."""
    maximo = max(s["valor"] for s in dados["series"])
    por_icone = valor_por_icone(maximo)
    fileiras = []
    for s in dados["series"]:
        icones = int(round(s["valor"] / por_icone))
        representado = icones * por_icone
        fileiras.append({
            "rotulo": s["rotulo"],
            "valor": s["valor"],
            "icones": icones,
            "representado": representado,
            "erro": round(representado - s["valor"], 4),
        })
    return {"valorPorIcone": por_icone, "fileiras": fileiras}


def checar_clareza(dados):
    """Checagens de redação: o que um editor riscaria na prova."""
    checagens = []
    stats = estatisticas(dados)
    valores = [s["valor"] for s in dados["series"]]
    palavras_titulo = len(dados["titulo"].split())

    if palavras_titulo > 12:
        checagens.append({"nivel": "aviso",
                          "mensagem": f"título com {palavras_titulo} palavras: manchete boa cabe em 12 — o resto é subtítulo"})
    else:
        checagens.append({"nivel": "ok", "mensagem": f"título direto ({palavras_titulo} palavras)"})

    if dados["fonte"]:
        checagens.append({"nivel": "ok", "mensagem": f"fonte citada: {dados['fonte']}"})
    else:
        checagens.append({"nivel": "erro",
                          "mensagem": "sem fonte: número sem origem não sai na página"})

    if dados["tipo"] in ("barras", "pictograma"):
        if dados["escalaMin"] != 0:
            checagens.append({"nivel": "erro",
                              "mensagem": f"escala cortada em {_fmt(dados['escalaMin'])}: barra que não começa no zero exagera a diferença — escala honesta começa em 0"})
        else:
            checagens.append({"nivel": "ok", "mensagem": "escala honesta: barras começam no zero"})
        if any(v < 0 for v in valores):
            checagens.append({"nivel": "erro",
                              "mensagem": "valor negativo em barras/pictograma: use linha ou separe ganhos e perdas"})
    else:  # linha
        if dados["escalaMin"] > min(valores):
            checagens.append({"nivel": "erro",
                              "mensagem": "escalaMin acima do menor valor: a linha some do gráfico"})
        elif dados["escalaMin"] != 0:
            checagens.append({"nivel": "aviso",
                              "mensagem": f"linha com escala a partir de {_fmt(dados['escalaMin'])}: aceitável, mas avise o leitor no eixo"})
        else:
            checagens.append({"nivel": "ok", "mensagem": "linha a partir do zero, sem truque"})

    if len(dados["series"]) > 12:
        checagens.append({"nivel": "aviso",
                          "mensagem": f"{len(dados['series'])} categorias: acima de 12, o olho desiste — agrupe as menores em 'outros'"})
    else:
        checagens.append({"nivel": "ok",
                          "mensagem": f"{len(dados['series'])} categorias, leitura tranquila"})

    if not dados["unidade"]:
        checagens.append({"nivel": "aviso",
                          "mensagem": "sem unidade: 42 o quê? bicicletas, mil pessoas, reais?"})

    rotulos = [s["rotulo"] for s in dados["series"]]
    if len(set(rotulos)) != len(rotulos):
        checagens.append({"nivel": "erro", "mensagem": "rótulos repetidos: duas categorias com o mesmo nome confundem a prova"})

    if min(valores) > 0 and max(valores) / min(valores) >= 20:
        checagens.append({"nivel": "aviso",
                          "mensagem": f"maior valor é {_fmt(round(max(valores) / min(valores), 1))}× o menor: considere destacar os extremos em texto"})

    if dados["tipo"] == "pictograma":
        pic = pictograma(dados)
        pior = max((abs(f["erro"]) for f in pic["fileiras"]), default=0)
        checagens.append({"nivel": "ok" if pior == 0 else "aviso",
                          "mensagem": f"cada ícone vale {_fmt(pic['valorPorIcone'])}"
                                      + ("" if pior == 0 else f"; arredondamento de até {_fmt(pior)} — declare na legenda")})

    nota = 100
    for c in checagens:
        nota -= 25 if c["nivel"] == "erro" else 10 if c["nivel"] == "aviso" else 0
    return {"checagens": checagens, "nota": max(0, nota), "estatisticas": stats}


def _esc(texto):
    return html.escape(str(texto), quote=True)


def _cabecalho(dados, largura):
    partes = [
        f'<rect width="{largura}" height="800" fill="{PAPEL}"/>',
        f'<rect x="0" y="0" width="{largura}" height="10" fill="{TINTA}"/>',
        f'<text x="56" y="76" font-family="Georgia, serif" font-size="40" font-weight="bold" fill="{TINTA}">{_esc(dados["titulo"])}</text>',
    ]
    y = 112
    if dados["subtitulo"]:
        partes.append(f'<text x="56" y="{y}" font-family="Georgia, serif" font-size="21" font-style="italic" fill="{CINZA}">{_esc(dados["subtitulo"])}</text>')
        y += 30
    if dados["unidade"]:
        partes.append(f'<text x="56" y="{y}" font-family="Arial, sans-serif" font-size="15" letter-spacing="1.5" fill="{CINZA}">EM {_esc(dados["unidade"].upper())}</text>')
    return partes


def _rodape(dados, largura):
    fonte = dados["fonte"] or "fonte não citada"
    return [
        f'<line x1="56" y1="742" x2="{largura - 56}" y2="742" stroke="{CINZA}" stroke-width="1"/>',
        f'<text x="56" y="768" font-family="Arial, sans-serif" font-size="15" fill="{CINZA}">Fonte: {_esc(fonte)}</text>',
        f'<text x="{largura - 56}" y="768" text-anchor="end" font-family="Arial, sans-serif" font-size="13" fill="{CINZA}">ARA 834 · INFOGRÁFICOS</text>',
    ]


def _svg_barras(dados, largura):
    series = dados["series"]
    topo, base = 190, 700
    esquerda, direita = 300, largura - 170
    maximo = max(s["valor"] for s in series) or 1
    passo = (base - topo) / len(series)
    altura_barra = min(46, passo * 0.62)
    partes = []
    for i, s in enumerate(series):
        y = topo + i * passo
        comprimento = max(2.0, (s["valor"] / maximo) * (direita - esquerda))
        cor = CORES[i % len(CORES)]
        partes.append(f'<text x="{esquerda - 16}" y="{y + altura_barra / 2 + 6:.0f}" text-anchor="end" font-family="Georgia, serif" font-size="20" fill="{TINTA}">{_esc(s["rotulo"])}</text>')
        partes.append(f'<rect x="{esquerda}" y="{y:.0f}" width="{comprimento:.0f}" height="{altura_barra:.0f}" fill="{cor}"/>')
        partes.append(f'<text x="{esquerda + comprimento + 12:.0f}" y="{y + altura_barra / 2 + 7:.0f}" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="{TINTA}">{_fmt(s["valor"])}</text>')
    partes.append(f'<line x1="{esquerda}" y1="{topo - 14}" x2="{esquerda}" y2="{base + 6}" stroke="{TINTA}" stroke-width="2"/>')
    return partes


def _icone_bicicleta(x, y, cor):
    """Pictograma simples: duas rodas e um quadro, desenhado à mão."""
    return (f'<g stroke="{cor}" stroke-width="3" fill="none">'
            f'<circle cx="{x}" cy="{y}" r="9"/><circle cx="{x + 26}" cy="{y}" r="9"/>'
            f'<path d="M{x} {y} L{x + 11} {y - 15} L{x + 26} {y} M{x + 11} {y - 15} L{x + 20} {y - 15} M{x + 6} {y - 17} h8"/></g>')


def _svg_pictograma(dados, largura):
    pic = pictograma(dados)
    topo, base = 200, 690
    esquerda = 300
    passo = (base - topo) / len(pic["fileiras"])
    partes = [
        f'<text x="{esquerda}" y="{topo - 34}" font-family="Arial, sans-serif" font-size="16" fill="{CINZA}">cada bicicleta = {_fmt(pic["valorPorIcone"])} {_esc(dados["unidade"])}</text>'
    ]
    for i, f in enumerate(pic["fileiras"]):
        y = topo + i * passo + 22
        cor = CORES[i % len(CORES)]
        partes.append(f'<text x="{esquerda - 16}" y="{y + 6:.0f}" text-anchor="end" font-family="Georgia, serif" font-size="20" fill="{TINTA}">{_esc(f["rotulo"])}</text>')
        for j in range(f["icones"]):
            partes.append(_icone_bicicleta(esquerda + 14 + j * 44, y, cor))
        fim = esquerda + 14 + f["icones"] * 44
        partes.append(f'<text x="{fim + 8}" y="{y + 7:.0f}" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="{TINTA}">{_fmt(f["valor"])}</text>')
    return partes


def _svg_linha(dados, largura):
    series = dados["series"]
    topo, base = 200, 660
    esquerda, direita = 130, largura - 90
    valores = [s["valor"] for s in series]
    minimo = min(dados["escalaMin"], min(valores))
    maximo = max(valores)
    if maximo == minimo:
        maximo = minimo + 1
    def px(i):
        return esquerda + i * (direita - esquerda) / max(1, len(series) - 1)
    def py(v):
        return base - (v - minimo) / (maximo - minimo) * (base - topo)
    partes = [
        f'<line x1="{esquerda}" y1="{base}" x2="{direita}" y2="{base}" stroke="{TINTA}" stroke-width="2"/>',
        f'<text x="{esquerda - 12}" y="{base + 5}" text-anchor="end" font-family="Arial, sans-serif" font-size="15" fill="{CINZA}">{_fmt(minimo)}</text>',
        f'<text x="{esquerda - 12}" y="{topo + 5}" text-anchor="end" font-family="Arial, sans-serif" font-size="15" fill="{CINZA}">{_fmt(maximo)}</text>',
    ]
    pontos = " ".join(f"{px(i):.0f},{py(s['valor']):.0f}" for i, s in enumerate(series))
    partes.append(f'<polyline points="{pontos}" fill="none" stroke="{CORES[0]}" stroke-width="4"/>')
    for i, s in enumerate(series):
        partes.append(f'<circle cx="{px(i):.0f}" cy="{py(s["valor"]):.0f}" r="7" fill="{PAPEL}" stroke="{CORES[0]}" stroke-width="3.5"/>')
        partes.append(f'<text x="{px(i):.0f}" y="{py(s["valor"]) - 18:.0f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="18" font-weight="bold" fill="{TINTA}">{_fmt(s["valor"])}</text>')
        partes.append(f'<text x="{px(i):.0f}" y="{base + 34}" text-anchor="middle" font-family="Georgia, serif" font-size="18" fill="{TINTA}">{_esc(s["rotulo"])}</text>')
    return partes


def gerar_svg(dados):
    """Infográfico completo em SVG 1200×800, determinístico."""
    largura = 1200
    corpo = {"barras": _svg_barras, "pictograma": _svg_pictograma,
             "linha": _svg_linha}[dados["tipo"]](dados, largura)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="800" '
        f'viewBox="0 0 {largura} 800" role="img" aria-label="{_esc(dados["titulo"])}">',
        *_cabecalho(dados, largura),
        *corpo,
        *_rodape(dados, largura),
        "</svg>",
    ]
    return "\n".join(partes) + "\n"


DADOS_DEMO = {
    "titulo": "Bicicletas compartilhadas por bairro",
    "subtitulo": "estações ativas na cidade fictícia de Vila Clara, dezembro de 2026",
    "fonte": "levantamento fictício da redação (demo offline)",
    "unidade": "bicicletas",
    "tipo": "barras",
    "escalaMin": 0,
    "series": [
        {"rotulo": "Centro", "valor": 420},
        {"rotulo": "Universidade", "valor": 355},
        {"rotulo": "Porto", "valor": 290},
        {"rotulo": "Jardim Alto", "valor": 210},
        {"rotulo": "Vila Operária", "valor": 165},
        {"rotulo": "Parque Novo", "valor": 90},
    ],
}


def demo():
    dados = dados_de_json(DADOS_DEMO)
    clareza = checar_clareza(dados)
    pic = pictograma(dados)
    return {
        "dados": dados,
        "estatisticas": clareza["estatisticas"],
        "checagens": clareza["checagens"],
        "nota": clareza["nota"],
        "pictograma": {"valorPorIcone": pic["valorPorIcone"],
                       "icones": [f["icones"] for f in pic["fileiras"]]},
    }


def grafico_svg():
    """assets/grafico.svg: o infográfico da demo, pelo próprio código."""
    return gerar_svg(dados_de_json(DADOS_DEMO))
