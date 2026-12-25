"""Desenha fotos/anjo.png: anjo de anatomia, com gorro de Natal, para o selo do envelope da Isa."""
import math
from pathlib import Path

from PIL import Image, ImageDraw

L, A = 1200, 900
VINHO, ESCURO, CARNE, OSSO = (122, 22, 40), (74, 10, 24), (176, 62, 48), (236, 222, 170)
VERDE, OURO = (120, 146, 122), (232, 168, 44)


def pena(d, x, y, ang, comp, larg, cor):
    """Pena com a base em x, y, ponta redonda e barras claras."""
    c, s = math.cos(ang), math.sin(ang)
    def p(u, v):
        return x + u * c - v * s, y + u * s + v * c
    lado = [(k / 12, larg * math.sin(math.pi * min(1, .12 + k / 12 * .8)) ** .6) for k in range(13)]
    d.polygon([p(k * comp, v) for k, v in lado] + [p(k * comp, -v) for k, v in reversed(lado)], fill=cor, outline=ESCURO, width=4)
    for k in (.45, .65, .84):
        d.line([p(k * comp, -larg * .7), p(k * comp + 8, larg * .7)], fill=OSSO, width=9)


def asa(d):
    """Asa esquerda: três fileiras de penas presas a um osso curvo."""
    osso = lambda k: (545 - 330 * k, 330 - 235 * k ** .8 + 60 * math.sin(k * math.pi))
    for comp, larg, n, cor in ((250, 24, 15, VINHO), (165, 21, 14, (150, 44, 58)), (90, 18, 14, (104, 16, 34))):
        for i in range(n):
            k = 1 - i / (n - 1) * .93
            x, y = osso(k)
            pena(d, x, y, math.radians(100 + 62 * k), comp * (.72 + .4 * math.sin(k * math.pi * .8)), larg, cor)
    d.line([osso(i / 20) for i in range(21)], fill=ESCURO, width=22, joint="curve")


def membro(d, pontos, cor):
    """Braço ou perna: círculos que mudam de raio entre os pontos (x, y, raio)."""
    for (x0, y0, r0), (x1, y1, r1) in zip(pontos, pontos[1:]):
        for i in range(41):
            k = i / 40
            x, y, r = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, r0 + (r1 - r0) * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=cor)


def corpo(cor_esq, cor_dir, folga):
    """Silhueta de manequim, uma cor de cada lado."""
    im = Image.new("RGBA", (L, A))
    for lado, cor in ((-1, cor_esq), (1, cor_dir)):
        meia = Image.new("RGBA", (L, A)); d = ImageDraw.Draw(meia); f = folga
        m = lambda pts: membro(d, [(600 + lado * x, y, r + f) for x, y, r in pts], cor)
        m([(0, 205, 22), (0, 260, 24)])
        m([(28, 285, 26), (72, 292, 24), (118, 400, 19), (168, 498, 13), (192, 530, 14), (206, 556, 7)])
        m([(28, 300, 42), (24, 370, 38), (18, 430, 34), (30, 500, 42)])
        m([(34, 520, 40), (32, 640, 28), (30, 690, 24), (28, 740, 25), (22, 835, 13), (30, 866, 12)])
        corte = Image.new("L", (L, A), 0)
        ImageDraw.Draw(corte).rectangle((0, 0, 600, A) if lado < 0 else (600, 0, L, A), fill=255)
        im.paste(meia, (0, 0), Image.composite(meia.getchannel("A"), Image.new("L", (L, A), 0), corte))
    return im


def main():
    im = Image.new("RGBA", (L, A))
    asa(ImageDraw.Draw(im))
    im.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT))
    im.alpha_composite(corpo(ESCURO, ESCURO, 7))
    im.alpha_composite(corpo(CARNE, VERDE, 0))
    d = ImageDraw.Draw(im)
    for i in range(5):                                     # costelas
        y = 312 + i * 24
        d.arc((606, y - 14, 606 + 62 - i * 5, y + 22), 200, 350, fill=OSSO, width=9)
        d.arc((594 - 62 + i * 5, y - 14, 594, y + 22), 190, 340, fill=VINHO, width=8)
    d.line((600, 285, 600, 490), fill=ESCURO, width=6)
    for y in range(545, 830, 38):                          # músculo de um lado, osso do outro
        d.line((556, y, 584, y + 26), fill=VINHO, width=8)
    d.line((632, 530, 630, 690), fill=OSSO, width=13)
    d.line((630, 712, 624, 836), fill=OSSO, width=11)
    d.ellipse((612, 684, 648, 718), fill=OSSO, outline=ESCURO, width=4)
    d.line((674, 300, 714, 396, 764, 494), fill=OSSO, width=9, joint="curve")
    for cx in (584, 612):                                  # coração aceso
        d.ellipse((cx - 17, 352, cx + 17, 386), fill=OURO)
    d.polygon([(568, 374), (628, 374), (598, 412)], fill=OURO)
    d.ellipse((552, 108, 648, 226), fill=ESCURO)           # cabeça
    d.ellipse((559, 115, 641, 219), fill=OSSO)
    d.pieslice((559, 115, 641, 219), 90, 270, fill=CARNE)
    for cx in (582, 618):
        d.ellipse((cx - 9, 164, cx + 9, 180), fill=ESCURO)
    d.line((586, 200, 614, 200), fill=ESCURO, width=6)
    d.polygon([(546, 140), (560, 70), (612, 34), (690, 62), (712, 110), (672, 98), (654, 140)], fill=(214, 28, 50))
    d.rounded_rectangle((538, 124, 662, 152), 14, fill="white")
    d.ellipse((692, 98, 736, 142), fill="white")
    caixa = im.getbbox()
    im = im.crop(caixa)
    destino = Path(__file__).with_name("fotos") / "anjo.png"
    im.save(destino)
    print(destino, im.size)


if __name__ == "__main__":
    main()
