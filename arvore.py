"""Desenha fotos/arvore.png: pinheiro galho por galho, com neve, fita, bolas e estrela.

gerar.py transforma o desenho em caracteres e usa luzes() para o pisca-pisca.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

X, Y, LARG, ALT = 125, 130, 720, 930      # área na cena
CX, TOPO, PE = 485, 262, 905              # centro, primeiro galho e barra da copa
ESTRELA = (CX, 222)
K = 2                                     # pontos do desenho por unidade da cena


def raio(y):
    t = max(0, min(1, (y - TOPO) / (PE - TOPO)))
    return 14 + 296 * t ** .92


def volta(y, a):
    """Ponto na superfície da copa; a = 0 é de frente para quem olha."""
    r = raio(y)
    return CX + r * math.sin(a), y + r * .2 * math.cos(a)


def helice(voltas, inicio, y0, y1, n):
    for i in range(n):
        t = i / (n - 1)
        y = y0 + (y1 - y0) * t ** .8
        yield y, inicio + voltas * 2 * math.pi * t


def luzes():
    rnd = random.Random(7)
    saida = []
    for y, a in helice(9, .8, 300, 925, 230):
        if math.cos(a) > .12:
            x, yy = volta(y, a)
            cor = rnd.choice(["#fff0b8", "#ffe08a", "#ffd76a", "#fff6da", "#ffb35c"])
            saida.append([round(CX + (x - CX) * .95), round(yy), cor])
    return saida


def mistura(a, b, t):
    t = max(0, min(1, t))
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def desenhar():
    rnd = random.Random(12)
    im = Image.new("RGBA", (LARG * K, ALT * K))
    d = ImageDraw.Draw(im)
    p = lambda x, y: ((x - X) * K, (y - Y) * K)
    linha = lambda a, b, cor, w: d.line([p(*a), p(*b)], fill=cor, width=max(1, round(w * K)))

    for i in range(44):                    # tronco
        x = CX - 22 + i
        linha((x, 930), (x, 1046), mistura((120, 74, 40), (48, 28, 18), i / 40 + rnd.uniform(-.12, .12)), 1.6)
    d.polygon([p(CX, TOPO - 10), p(CX - raio(PE) * .86, PE - 4), p(CX, PE + 34), p(CX + raio(PE) * .86, PE - 4)], fill=(6, 34, 26))

    andares = 14                           # de baixo para cima: o de cima cobre o de baixo
    for k in range(andares, -1, -1):
        y = TOPO + (PE - TOPO) * (k / andares) ** .93
        r = raio(y)
        n = max(7, round(9 + r / 9))
        galhos = [(-1.62 + 3.24 * (i + rnd.uniform(-.35, .35)) / (n - 1)) for i in range(n)]
        for a in sorted(galhos, key=math.cos):
            comp = r * rnd.uniform(.9, 1.1)
            queda = 12 + r * .13
            frente = math.cos(a)
            clara = .4 + .26 * frente - .32 * math.sin(a) + rnd.uniform(-.1, .1)
            nevado = rnd.random() < .42
            passos = max(9, round(comp / 5))
            ant = None
            for j in range(passos + 1):
                t = j / passos
                x = CX + comp * math.sin(a) * t
                yy = y - 26 * (1 - t) + queda * t ** 1.4 + comp * .2 * frente * t - 9 * max(0, t - .75) * 4 * .4
                if ant and t > .25:
                    linha(ant, (x, yy), (58, 42, 26), 1.6)
                    dirr = math.atan2(yy - ant[1], x - ant[0])
                    tam = (15 + r * .035) * (1 - .55 * t)
                    for lado in (-1, 1):
                        for _ in range(2):
                            ang = dirr + lado * rnd.uniform(.45, 1.05)
                            f = clara * (.1 + 1.05 * t ** 1.3) + rnd.uniform(-.09, .09)
                            cor = mistura((4, 38, 30), (44, 150, 78), f * 1.3) if f < .77 else mistura((44, 150, 78), (150, 222, 128), (f - .77) * 2.4)
                            fim = (x + math.cos(ang) * tam, yy + math.sin(ang) * tam + 2)
                            linha((x, yy), fim, cor, 1.9)
                ant = (x, yy)
            if nevado:                     # neve pousada na ponta do galho
                for j in range(3):
                    t = .9 + j * .05
                    x = CX + comp * math.sin(a) * t
                    yy = y - 26 * (1 - t) + queda * t ** 1.4 + comp * .2 * frente * t - 6
                    w, h = rnd.uniform(6, 11), rnd.uniform(2.6, 4.4)
                    d.ellipse([*p(x - w, yy - h), *p(x + w, yy + h)], fill=mistura((150, 176, 214), (250, 252, 255), clara + .25))

    # fita dourada em espiral, com dobra clara em cima e escura embaixo
    pontos = list(helice(4.6, -1.3, 318, 870, 900))
    for (y1, a1), (y2, a2) in zip(pontos, pontos[1:]):
        if math.cos(a1) > -.02:
            u, v = volta(y1, a1), volta(y2, a2)
            brilho = .55 - .35 * math.sin(a1) + .3 * math.sin(a1 * 9)
            larg = 6 + raio(y1) * .026
            for dy, extra in ((larg * .34, -.4), (0, 0), (-larg * .34, .3)):
                linha((u[0], u[1] + dy), (v[0], v[1] + dy), mistura((132, 76, 14), (255, 226, 128), brilho + extra), larg * .42)

    # bolas, das menores no alto às maiores embaixo
    cores = [(206, 18, 38), (240, 178, 44), (206, 18, 38), (226, 234, 246), (240, 178, 44)]
    bolas = []
    for i, (y, a) in enumerate(helice(6.4, .5, 345, 915, 66)):
        x, yy = volta(y, a)
        rb = 9 + raio(y) * .043
        if math.cos(a) > .2 and all(math.hypot(x - bx, yy - by) > rb + br + 12 for bx, by, br in bolas):
            bolas.append((x, yy, rb))
            cor = cores[len(bolas) % len(cores)]
            d.ellipse([*p(x - rb - 2, yy - rb + 3), *p(x + rb + 4, yy + rb + 7)], fill=(4, 26, 20))
            n = 26
            for j in range(n):             # esfera: da borda escura ao brilho
                t = j / n
                q = rb * (1 - t)
                c = mistura(tuple(v * .3 for v in cor), cor, t * 2) if t < .5 else mistura(cor, (255, 255, 255), (t - .5) * .9)
                ox, oy = x - rb * .34 * t, yy - rb * .38 * t
                d.ellipse([*p(ox - q, oy - q), *p(ox + q, oy + q)], fill=c)
            h = rb * .2
            d.ellipse([*p(x - rb * .42 - h, yy - rb * .46 - h), *p(x - rb * .42 + h, yy - rb * .46 + h)], fill=(255, 255, 255))
            d.rectangle([*p(x - 3.5, yy - rb - 5), *p(x + 3.5, yy - rb + 1)], fill=(214, 168, 70))

    # estrela facetada
    ex, ey = ESTRELA
    pts = [(ex + math.sin(i * math.pi / 5) * (27 if i % 2 else 64), ey - math.cos(i * math.pi / 5) * (27 if i % 2 else 64)) for i in range(10)]
    for i in range(10):
        a, b = pts[i], pts[(i + 1) % 10]
        d.polygon([p(ex, ey), p(*a), p(*b)], fill=(255, 240, 168) if i % 2 else (238, 170, 40))
    d.ellipse([*p(ex - 11, ey - 11), *p(ex + 11, ey + 11)], fill=(255, 253, 232))
    return im.filter(ImageFilter.GaussianBlur(.6))


if __name__ == "__main__":
    destino = Path(__file__).resolve().parent / "fotos" / "arvore.png"
    desenhar().save(destino)
    print(destino)
