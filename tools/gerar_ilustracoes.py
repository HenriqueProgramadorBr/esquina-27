"""Ilustrações originais no estilo de placa de rua. Uso: python3 tools/gerar_ilustracoes.py"""
from pathlib import Path

ASFALTO, CAL, AMARELO, CONCRETO, AZUL = "#141517", "#ECEBE6", "#F2C200", "#A3A49F", "#2743B8"
OUT = Path(__file__).resolve().parent.parent / "assets" / "img"


def svg(nome, w, h, fundo, corpo):
    (OUT / f"{nome}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<rect width="{w}" height="{h}" fill="{fundo}"/>{corpo}</svg>\n', encoding="utf-8")


def ret(x, y, w, h, cor, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{cor}" {extra}/>'


def circ(x, y, r, cor, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}" {extra}/>'


def path(d, cor="none", traco=None, larg=0):
    s = f' stroke="{traco}" stroke-width="{larg}" stroke-linecap="round" stroke-linejoin="round"' if traco else ""
    return f'<path d="{d}" fill="{cor}"{s}/>'


def poste(x, y, w, h):
    s = f'<clipPath id="p{x}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w*.2}"/></clipPath>'
    s += ret(x, y, w, h, CAL, w * .2) + f'<g clip-path="url(#p{x})">'
    passo = w * 1.1
    k = y - w
    i = 0
    while k < y + h + w:
        cor = AZUL if i % 2 else "#C7372F"
        s += path(f"M{x} {k+w*.8}L{x+w} {k}V{k+passo*.45}L{x} {k+w*.8+passo*.45}Z", cor)
        k += passo * .75
        i += 1
    return s + "</g>" + ret(x - w * .15, y - w * .35, w * 1.3, w * .35, CONCRETO) + ret(x - w * .15, y + h, w * 1.3, w * .35, CONCRETO)


def cadeira(x, y, e=1.0, cor=CAL):
    s = f'<g transform="translate({x} {y}) scale({e})">'
    s += path("M40 0H130Q160 0 156 30L138 250H60L20 40Q16 0 40 0Z", cor)
    s += ret(55, 250, 250, 55, cor, 20) + ret(175, 185, 130, 24, CONCRETO, 12) + ret(205, 205, 18, 50, CONCRETO)
    s += ret(170, 305, 40, 110, CONCRETO) + ret(90, 415, 200, 30, cor, 15)
    s += path("M290 290L370 330L385 420", traco=CONCRETO, larg=22) + ret(350, 415, 90, 24, cor, 8)
    return s + "</g>"


# Fachada (hero)
c = ret(0, 700, 1600, 200, "#232529") + ret(150, 90, 1300, 610, AZUL)
c += ret(150, 90, 1300, 130, AMARELO)
c += f'<text x="800" y="190" text-anchor="middle" font-family="Arial Narrow,Arial,sans-serif" font-weight="900" font-size="104" letter-spacing="14" fill="{ASFALTO}">ESQUINA 27</text>'
c += ret(220, 270, 760, 430, ASFALTO) + ret(1060, 270, 250, 430, ASFALTO) + ret(1085, 295, 200, 300, "#3B57C4") + circ(1100, 520, 10, AMARELO)
c += cadeira(330, 330, .8) + cadeira(660, 330, .8, AMARELO) + ret(590, 270, 14, 430, AZUL)
c += poste(1355, 330, 60, 260) + ret(0, 760, 1600, 12, AMARELO, 0, 'opacity=".8"')
svg("fachada", 1600, 900, ASFALTO, c)

# Galeria
tes = circ(200, 560, 90, "none", f'stroke="{ASFALTO}" stroke-width="40"') + circ(600, 560, 90, "none", f'stroke="{ASFALTO}" stroke-width="40"')
tes += path("M262 495L560 130", traco=ASFALTO, larg=44) + path("M538 495L240 130", traco=ASFALTO, larg=44) + circ(400, 326, 18, CAL)
svg("tesoura", 800, 750, AMARELO, tes)

maq = ret(280, 200, 240, 460, CAL, 60) + ret(280, 130, 240, 90, CONCRETO, 10)
maq += "".join(ret(292 + i * 28, 80, 16, 60, CONCRETO) for i in range(8)) + ret(370, 290, 60, 130, AZUL, 30) + circ(400, 560, 28, AMARELO)
svg("maquina", 800, 750, AZUL, ret(150, 0, 500, 750, ASFALTO) + maq)

nav = path("M130 420L540 190Q610 170 620 240L230 470Z", CAL) + path("M180 455L600 560Q650 590 610 630Q590 650 550 630L150 480Z", AMARELO) + circ(185, 455, 22, ASFALTO)
svg("navalha", 800, 750, ASFALTO, ret(60, 60, 680, 630, "#232529") + nav)

pen = ret(120, 250, 560, 90, ASFALTO, 20) + "".join(ret(140 + i * 27, 330, 12, 150 if i < 10 else 110, ASFALTO, 4) for i in range(20))
svg("pente", 800, 750, CONCRETO, pen + ret(120, 560, 560, 30, AMARELO))

svg("poste", 800, 750, ASFALTO, circ(400, 375, 290, AZUL) + poste(330, 130, 140, 490))
svg("cadeira", 800, 750, CAL, ret(0, 600, 800, 150, ASFALTO) + cadeira(190, 160, 1.02, ASFALTO))


def retrato(nome, fundo, pele, cabelo, camisa, estilo):
    s = path("M60 900Q90 640 300 640Q510 640 540 900Z", camisa) + ret(250, 520, 100, 150, pele)
    s += circ(172, 390, 34, pele) + circ(428, 390, 34, pele)
    s += path("M170 310Q170 190 300 190Q430 190 430 310V430Q430 580 300 580Q170 580 170 430Z", pele)
    if estilo == "topete":
        s += path("M165 350Q140 160 290 150Q330 80 440 130Q470 170 435 350Q420 260 370 245Q260 290 190 260Q170 290 165 350Z", cabelo)
    elif estilo == "cacheado":
        s += "".join(circ(x, y, 52, cabelo) for x, y in [(180, 270), (200, 205), (260, 165), (330, 160), (395, 195), (425, 265)])
    else:
        s += path("M168 330Q170 180 300 180Q430 180 432 330Q400 250 300 245Q200 250 168 330Z", cabelo)
    if estilo != "cacheado":
        s += path("M170 420Q190 480 250 470Q300 450 350 470Q410 480 430 420V450Q430 610 300 620Q170 610 170 450Z", cabelo)
    s += circ(245, 370, 13, ASFALTO) + circ(355, 370, 13, ASFALTO)
    s += path("M258 505Q300 532 342 505", traco=CAL if estilo != "cacheado" else ASFALTO, larg=12)
    svg(nome, 600, 900, fundo, s)


retrato("equipe-davi", AMARELO, "#8D5A3B", ASFALTO, AZUL, "topete")
retrato("equipe-rui", AZUL, "#D9A988", "#4A3426", ASFALTO, "raspado")
retrato("equipe-nina", CONCRETO, "#B57E5C", "#1E1A18", "#C7372F", "cacheado")

svg("og", 1200, 630, ASFALTO, ret(0, 0, 1200, 24, AMARELO) + poste(1000, 140, 80, 350) +
    f'<text x="80" y="330" font-family="Arial Narrow,Arial,sans-serif" font-weight="900" font-size="150" fill="{AMARELO}">ESQUINA 27</text>'
    f'<text x="86" y="410" font-family="Arial,sans-serif" font-size="34" fill="{CAL}">Barbearia fictícia · projeto conceitual</text>')
(OUT / "favicon.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="{AMARELO}"/>'
    f'<text x="32" y="46" text-anchor="middle" font-family="Arial Narrow,Arial" font-weight="900" font-size="40" fill="{ASFALTO}">27</text></svg>\n', encoding="utf-8")
print("ok")
