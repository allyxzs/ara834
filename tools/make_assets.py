#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 834 com PIL.

Desenha a mesa de redação: prova impressa do infográfico, tesoura,
pote de cola, recortes e o carimbo de aprovação. Determinístico.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
L, A = 1100, 680

MADEIRA = (138, 95, 54)
PAPEL = (247, 241, 222)
TINTA = (34, 32, 27)
CINZA = (110, 103, 90)
CORES = [(179, 64, 42), (29, 111, 92), (36, 80, 126),
         (217, 138, 31), (92, 74, 125), (125, 140, 42)]
BAIRROS = [("Centro", 420), ("Universidade", 355), ("Porto", 290),
           ("Jardim Alto", 210), ("Vila Operária", 165), ("Parque Novo", 90)]


def fonte(tamanho, negrito=False, serifada=False):
    if serifada:
        nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    else:
        nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for nome in nomes:
        if os.path.exists(nome):
            return ImageFont.truetype(nome, tamanho)
    return ImageFont.load_default()


def mesa(d):
    d.rectangle([0, 0, L, A], fill=MADEIRA)
    for x in range(0, L, 122):
        d.line([x, 0, x - 18, A], fill=(124, 83, 48), width=4)
    d.ellipse([930, 26, 1024, 120], outline=(60, 35, 15), width=5)  # marca de copo


def prova(base, progresso=1.0):
    """Folha do infográfico; progresso anima as barras crescendo."""
    folha = Image.new("RGBA", (660, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(folha)
    d.rectangle([14, 16, 650, 552], fill=(0, 0, 0, 90))
    d.rectangle([6, 6, 642, 544], fill=PAPEL, outline=TINTA, width=2)
    d.rectangle([6, 6, 642, 16], fill=TINTA)
    d.text((36, 34), "Bicicletas compartilhadas", font=fonte(33, True, True), fill=TINTA)
    d.text((36, 76), "por bairro — Vila Clara (fictícia)", font=fonte(19, False, True), fill=CINZA)
    d.text((36, 106), "EM BICICLETAS", font=fonte(14, True), fill=CINZA)
    esquerda, direita = 216, 540
    maximo = max(v for _, v in BAIRROS)
    for i, (rotulo, valor) in enumerate(BAIRROS):
        y = 150 + i * 56
        f = fonte(18, serifada=True)
        d.text((esquerda - 14 - d.textlength(rotulo, font=f), y + 6), rotulo, font=f, fill=TINTA)
        comprimento = (valor / maximo) * (direita - esquerda) * progresso
        d.rectangle([esquerda, y, esquerda + max(2, comprimento), y + 34], fill=CORES[i])
        if progresso > 0.92:
            d.text((esquerda + comprimento + 10, y + 5), str(valor),
                   font=fonte(19, True), fill=TINTA)
    d.line([esquerda, 140, esquerda, 492], fill=TINTA, width=3)
    d.line([36, 502, 612, 502], fill=CINZA, width=1)
    d.text((36, 512), "Fonte: levantamento fictício da redação (demo offline)",
           font=fonte(14), fill=CINZA)
    folha = folha.rotate(0.5, expand=True, resample=Image.BICUBIC)
    base.paste(folha, (196, 66), folha)


def carimbo(base, visivel=True):
    if not visivel:
        return
    selo = Image.new("RGBA", (250, 74), (0, 0, 0, 0))
    d = ImageDraw.Draw(selo)
    d.rectangle([4, 4, 246, 70], outline=(29, 111, 92, 225), width=5)
    f = fonte(34, True)
    texto = "APROVADO"
    d.text(((250 - d.textlength(texto, font=f)) / 2, 16), texto, font=f,
           fill=(29, 111, 92, 225))
    selo = selo.rotate(11, expand=True, resample=Image.BICUBIC)
    base.paste(selo, (640, 512), selo)


def tesoura(d, cx, cy):
    d.polygon([(cx - 12, cy - 96), (cx + 2, cy), (cx + 16, cy - 96)],
              fill=(201, 204, 209), outline=(125, 130, 136))
    d.polygon([(cx + 6, cy - 92), (cx + 34, cy + 6), (cx + 44, cy - 80)],
              fill=(201, 204, 209), outline=(125, 130, 136))
    d.ellipse([cx - 30, cy + 2, cx + 8, cy + 52], outline=(179, 64, 42), width=9)
    d.ellipse([cx + 16, cy + 8, cx + 54, cy + 58], outline=(179, 64, 42), width=9)


def pote_cola(d, cx, cy):
    d.ellipse([cx - 42, cy - 16, cx + 42, cy + 12], fill=(233, 223, 194),
              outline=(110, 103, 90), width=3)
    d.rounded_rectangle([cx - 46, cy, cx + 46, cy + 72], radius=10,
                        fill=(240, 232, 208), outline=(110, 103, 90), width=3)
    f = fonte(16, True)
    d.text((cx - d.textlength("COLA", font=f) / 2, cy + 18), "COLA", font=f, fill=TINTA)
    f2 = fonte(13, True)
    d.text((cx - d.textlength("BRANCA", font=f2) / 2, cy + 40), "BRANCA", font=f2, fill=TINTA)


def recorte(base, caixa, texto, rotacao):
    x0, y0, x1, y1 = caixa
    folha = Image.new("RGBA", (x1 - x0 + 16, y1 - y0 + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(folha)
    d.rectangle([10, 12, x1 - x0 + 10, y1 - y0 + 12], fill=(0, 0, 0, 80))
    d.rectangle([4, 4, x1 - x0 + 4, y1 - y0 + 4], fill=PAPEL)
    f = fonte(16, serifada=True)
    palavras, linhas, atual = texto.split(), [], ""
    for palavra in palavras:
        if d.textlength(atual + " " + palavra, font=f) > x1 - x0 - 24:
            linhas.append(atual)
            atual = palavra
        else:
            atual = (atual + " " + palavra).strip()
    linhas.append(atual)
    for i, linha in enumerate(linhas):
        d.text((14, 12 + i * 22), linha, font=f, fill=TINTA)
    folha = folha.rotate(rotacao, expand=True, resample=Image.BICUBIC)
    base.paste(folha, (x0 - 8, y0 - 8), folha)


def cena(progresso=1.0):
    img = Image.new("RGB", (L, A), MADEIRA)
    d = ImageDraw.Draw(img)
    mesa(d)
    # cabeçalho de jornal
    d.rectangle([250, 18, 850, 84], fill=PAPEL, outline=TINTA, width=2)
    d.rectangle([250, 18, 850, 26], fill=TINTA)
    f = fonte(32, True, True)
    texto = "ARA 834 · Infográficos"
    d.text(((L - d.textlength(texto, font=f)) / 2, 34), texto, font=f, fill=TINTA)
    recorte(img, (26, 120, 196, 196), '"número sem fonte não sai na página"', 4)
    recorte(img, (36, 470, 206, 546), '"escala honesta começa no zero"', -3)
    tesoura(ImageDraw.Draw(img), 96, 330)
    pote_cola(ImageDraw.Draw(img), 984, 470)
    recorte(img, (884, 150, 1054, 226), "nota de clareza: 100/100", -4)
    prova(img, progresso)
    carimbo(img, visivel=progresso >= 1.0)
    return img


def main():
    assets = os.path.join(RAIZ, "assets")
    os.makedirs(assets, exist_ok=True)
    cena(1.0).save(os.path.join(assets, "print.png"))
    quadros = [cena(p / 11) for p in range(12)]
    quadros += [quadros[-1]] * 4
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("print.png e demo.gif gerados em assets/")


if __name__ == "__main__":
    main()
