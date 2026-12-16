"""CLI do ARA 834 Infográficos."""
import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _carregar(arquivo):
    if not arquivo:
        return core.dados_de_json(core.DADOS_DEMO)
    with open(arquivo, encoding="utf-8") as f:
        return core.dados_de_json(json.load(f))


def _imprimir_clareza(dados):
    clareza = core.checar_clareza(dados)
    stats = clareza["estatisticas"]
    print(f'"{dados["titulo"]}" ({dados["tipo"]}) — nota de clareza {clareza["nota"]}/100')
    for c in clareza["checagens"]:
        print(f'  [{c["nivel"]}] {c["mensagem"]}')
    print(f'  total {core._fmt(stats["total"])} · média {core._fmt(stats["media"])} · '
          f'maior {stats["maior"]["rotulo"]} ({core._fmt(stats["maior"]["valor"])}) · '
          f'menor {stats["menor"]["rotulo"]} ({core._fmt(stats["menor"]["valor"])})')
    return clareza


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara834",
        description="ARA 834 Infográficos — dados complexos virando imagem "
                    "clara, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 834 Infográficos {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG do infográfico da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="mesa de redação em 127.0.0.1:8340")
    s.add_argument("--porta", type=int, default=8340)
    ge = sub.add_parser("gerar", help="gera o infográfico SVG dos dados")
    ge.add_argument("dados", nargs="?", help="JSON com titulo/fonte/series (padrão: demo)")
    ge.add_argument("--svg", help="arquivo de saída (padrão: stdout)")
    ge.add_argument("--tipo", choices=core.TIPOS, help="força barras/pictograma/linha")
    ch = sub.add_parser("checar", help="checagens de clareza dos dados")
    ch.add_argument("dados", nargs="?", help="JSON com titulo/fonte/series (padrão: demo)")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            d = core.demo()
            dados = d["dados"]
            print(f'ARA 834 · Infográficos — demo: "{dados["titulo"]}"')
            _imprimir_clareza(dados)
            for parte in d["estatisticas"]["participacoes"]:
                print(f'  {parte["rotulo"]}: {core._fmt(parte["percentual"])}% do total')
            print(f'Pictograma: cada bicicleta = {core._fmt(d["pictograma"]["valorPorIcone"])} '
                  f'{dados["unidade"]}; ícones por bairro: {d["pictograma"]["icones"]}')
            print("Tudo local: nenhum dado sai desta máquina.")
        elif args.comando == "grafico":
            pasta = os.path.dirname(os.path.abspath(args.arquivo))
            os.makedirs(pasta, exist_ok=True)
            with open(args.arquivo, "w", encoding="utf-8") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "gerar":
            dados = _carregar(args.dados)
            if args.tipo:
                dados = {**dados, "tipo": args.tipo}
            svg = core.gerar_svg(dados)
            if args.svg:
                with open(args.svg, "w", encoding="utf-8") as f:
                    f.write(svg)
                print(f'infográfico ({dados["tipo"]}) gravado em {args.svg}')
            else:
                sys.stdout.write(svg)
        elif args.comando == "checar":
            clareza = _imprimir_clareza(_carregar(args.dados))
            if any(c["nivel"] == "erro" for c in clareza["checagens"]):
                return 1
    except (core.ErroDados, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
