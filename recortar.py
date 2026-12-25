"""Prepara as fotos da cena (roda uma vez; precisa de Pillow e numpy).

fotos/cachorro_noel.jpg     -> fotos/noel.png              (sem o fundo)
fotos/doberman_presente.png -> fotos/caixa_<cor>.png       (uma de cada cor)
Também monta rena.png, treno.png, treno_vazio.png, terra.png e lua.png.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOTOS = Path(__file__).resolve().parent / "fotos"

# nome: (cor da caixa, cor do laço)
CORES = {
    "vermelha": ((214, 30, 44), (245, 196, 66)),
    "verde": ((24, 150, 78), (240, 240, 245)),
    "azul": ((38, 98, 230), (245, 196, 66)),
    "roxa": ((140, 62, 214), (255, 128, 190)),
    "dourada": ((236, 172, 40), (190, 24, 40)),
    "rosa": ((240, 96, 160), (240, 240, 245)),
}


def poligono(tam, pontos):
    m = Image.new("L", tam, 0)
    ImageDraw.Draw(m).polygon(pontos, fill=255)
    return np.array(m) > 0


CAO = [(465, 178), (480, 158), (500, 146), (512, 144), (560, 112), (595, 98), (622, 93), (650, 100),
       (675, 122), (700, 158), (715, 188), (722, 182), (775, 177), (815, 151), (850, 125), (898, 104),
       (893, 120), (875, 155), (845, 190), (805, 230), (780, 224), (769, 228), (771, 240), (768, 300),
       (762, 326), (748, 326), (790, 350), (815, 378), (833, 398), (836, 420), (855, 442), (857, 465),
       (840, 498), (825, 545), (790, 578), (764, 598), (770, 638), (782, 680), (775, 695), (760, 698),
       (740, 685), (740, 665), (748, 640), (742, 609), (680, 626), (675, 640), (664, 700), (662, 770),
       (668, 820), (662, 840), (640, 848), (612, 840), (608, 815), (615, 790), (625, 700), (620, 629),
       (550, 630), (523, 626), (520, 650), (522, 740), (528, 780), (524, 820), (505, 835), (480, 851),
       (462, 840), (458, 818), (468, 795), (485, 775), (488, 730), (475, 680), (463, 620), (462, 600),
       (445, 570), (440, 545), (437, 535), (415, 505), (404, 480), (405, 455), (418, 440), (430, 400),
       (440, 385), (430, 350), (422, 320), (428, 308), (452, 308), (445, 288), (432, 262), (415, 268),
       (395, 285), (388, 275), (393, 235), (410, 205), (440, 188)]
SACO = [(182, 478), (200, 462), (240, 435), (300, 433), (340, 447), (365, 465), (365, 500), (345, 518),
        (390, 550), (425, 600), (447, 650), (455, 700), (448, 770), (425, 800), (370, 815), (280, 830),
        (185, 838), (130, 820), (105, 775), (115, 730), (125, 650), (155, 580), (200, 525), (182, 505)]


def noel():
    im = Image.open(FOTOS / "cachorro_noel.jpg").convert("RGB")
    m = poligono(im.size, CAO) | poligono(im.size, SACO)
    alfa = Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(alfa)
    im.crop(alfa.getbbox()).save(FOTOS / "noel.png")


def caixas():
    im = Image.open(FOTOS / "doberman_presente.png").convert("RGBA")
    a = np.array(im).astype(float)
    r, g, b, alfa = (a[..., i] for i in range(4))
    # fundo branco: só o que está ligado à borda da imagem
    tinta = im.convert("RGB")
    w, h = im.size
    for canto in ((0, 0), (w - 1, 0), (w - 1, h - 1), (0, h // 3)):
        ImageDraw.floodfill(tinta, canto, (0, 255, 0), thresh=60)
    fundo = (np.array(tinta) == (0, 255, 0)).all(axis=2) | (alfa < 40)
    cara = poligono(im.size, [(62, 185), (75, 160), (110, 142), (165, 140), (205, 150), (222, 190),
                              (220, 250), (195, 300), (140, 350), (80, 398), (30, 408), (5, 385),
                              (5, 350), (30, 310), (62, 240)])
    ys, xs = np.indices(r.shape)
    # a sombra no chão fica fora do contorno da caixa
    contorno = poligono(im.size, [(0, 0), (378, 0), (357, 85), (351, 350), (290, 407), (18, 388), (0, 200)])
    fundo |= ~contorno & ~cara
    laco = (r - g > 45) & (r - b > 30)
    laco = np.array(Image.fromarray(laco.astype(np.uint8) * 255)
                    .filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
    laco = (laco | (ys < 78)) & ~cara
    luz = (0.3 * r + 0.59 * g + 0.11 * b)
    face = np.where(ys < 118, 1.12, np.where(xs > 290, .62, .88))   # tampa, lado e frente
    for nome, (cor, fita) in CORES.items():
        s = a.copy()
        caixa = ~fundo & ~cara & ~laco
        for i in range(3):
            s[..., i] = np.where(caixa, cor[i] * face * np.clip(.72 + luz / 130, .5, 1.25), s[..., i])
            s[..., i] = np.where(laco, fita[i] * np.clip(.25 + luz / 75, .3, 1.15), s[..., i])
        s[..., 3] = np.where(fundo, 0, 255)
        Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).save(FOTOS / f"caixa_{nome}.png")


def so_cachorro():
    im = Image.open(FOTOS / "cachorro_noel.jpg").convert("RGB")
    im.putalpha(Image.fromarray(poligono(im.size, CAO).astype(np.uint8) * 255))
    return im


def rena():
    """O mesmo cachorro de rena: roupa vira pelo marrom, gorro vira chifre, nariz acende."""
    im = so_cachorro()
    a = np.array(im).astype(float)
    r, g, b, alfa = (a[..., i] for i in range(4))
    ys, xs = np.indices(r.shape)
    luz = .3 * r + .59 * g + .11 * b
    lingua = (np.abs(xs - 536) < 40) & (ys > 325) & (ys < 420)
    frutas = (np.abs(xs - 540) < 32) & (np.abs(ys - 436) < 20)
    vermelho = (r - g > 45) & (r - b > 35) & ~lingua & ~frutas
    branco = (np.minimum(np.minimum(r, g), b) > 135) & ~lingua & ((ys < 290) | (ys > 300)) & (ys < 632)
    branco &= ~((np.abs(xs - 540) < 75) & (ys > 280) & (ys < 420))
    gorro = (ys < 262) & (vermelho | branco) & (xs < 700)
    for i, (pelo, claro) in enumerate(zip((168, 104, 52), (240, 218, 180))):
        a[..., i] = np.where(vermelho, pelo * np.clip(.35 + luz / 95, .4, 1.3), a[..., i])
        a[..., i] = np.where(branco, claro * np.clip(luz / 225, .5, 1.05), a[..., i])
        a[..., i] = np.where(gorro, pelo * np.clip(.45 + luz / 330, .5, 1.1), a[..., i])
    # o gorro perde a ponta e o pompom; sobra só o topo da cabeça
    topo = ((xs - 552) / 112) ** 2 + ((ys - 232) / 108) ** 2 < 1
    a[..., 3] = np.where((ys < 232) & (xs > 440) & (xs < 722) & gorro & ~topo, 0, alfa)
    a[..., 3] = np.where((xs > 664) & (xs < 746) & (ys < 290) & (branco | (vermelho & (ys < 215))), 0, a[..., 3])
    folga = Image.new("RGBA", (im.width, im.height + 170))
    folga.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 170))
    fundo = Image.new("RGBA", folga.size)
    d = ImageDraw.Draw(fundo)
    for s in (-1, 1):                            # chifres, atrás da cabeça
        px = lambda x, y: (552 + s * x, 170 + y)
        for cor, w in (((92, 56, 28), 34), ((206, 160, 96), 22)):
            for linha in ([(45, 150), (80, 70), (135, 10), (150, -80), (120, -140)],
                          [(100, 48), (185, 20), (215, -40)], [(145, -40), (205, -75), (210, -125)],
                          [(78, 74), (60, 10), (75, -45)]):
                pts = [px(*q) for q in linha]
                d.line(pts, fill=cor, width=w, joint="curve")
                for q in pts:
                    d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=cor)
    fundo.alpha_composite(folga)
    d = ImageDraw.Draw(fundo)
    d.ellipse([500, 432, 574, 502], fill=(225, 20, 36))
    d.ellipse([514, 442, 536, 462], fill=(255, 190, 190))
    d.ellipse([514, 590, 566, 642], fill=(244, 190, 50))          # guizo
    d.ellipse([532, 616, 548, 632], fill=(70, 45, 10))
    fundo.crop(fundo.getbbox()).save(FOTOS / "rena.png")


def treno():
    tam = (900, 760)
    frente = Image.new("RGBA", tam)
    d = ImageDraw.Draw(frente)
    casco = [(70, 330), (120, 345), (165, 430), (250, 470), (560, 470), (650, 430), (700, 350), (745, 300),
             (800, 300), (815, 345), (775, 365), (745, 470), (690, 590), (600, 630), (230, 630), (130, 560), (85, 440)]
    d.polygon(casco, fill=(196, 22, 38))
    d.polygon([(105, 480), (740, 480), (690, 590), (600, 630), (230, 630), (130, 560)], fill=(150, 12, 30))
    d.line(casco[:11], fill=(248, 200, 70), width=22, joint="curve")
    for x in range(220, 640, 95):                # estrelinhas do casco
        d.regular_polygon((x, 548, 26), 4, rotation=45, fill=(248, 200, 70))
    for x in (260, 560):
        d.line([(x, 625), (x, 700)], fill=(200, 150, 50), width=20)
    d.line([(60, 700), (720, 700), (800, 685), (850, 635), (850, 585), (815, 570)], fill=(248, 200, 70), width=24, joint="curve")
    frente.save(FOTOS / "treno_vazio.png")
    cheio = Image.new("RGBA", tam)
    foto = Image.open(FOTOS / "cachorro_noel.jpg").convert("RGB")
    foto.putalpha(Image.fromarray(poligono(foto.size, SACO).astype(np.uint8) * 255))
    saco = foto.crop(foto.getbbox())
    saco = saco.resize((300, round(300 * saco.height / saco.width)))
    cheio.alpha_composite(saco, (95, 190))
    cao = so_cachorro().crop((385, 90, 900, 640))
    cheio.alpha_composite(cao, (300, 0))
    cheio.alpha_composite(frente)
    cheio.save(FOTOS / "treno.png")


TERRAS = [  # contornos simplificados (longitude, latitude)
    [(-80, 8), (-72, 12), (-60, 9), (-50, 1), (-35, -6), (-39, -16), (-48, -26), (-57, -36), (-65, -42),
     (-68, -54), (-74, -50), (-71, -30), (-70, -18), (-81, -5)],
    [(-125, 48), (-110, 23), (-105, 19), (-95, 15), (-83, 8), (-84, 15), (-88, 21), (-97, 24), (-94, 30), (-82, 29),
     (-80, 25), (-80, 32), (-70, 43), (-55, 50), (-65, 60), (-80, 62), (-95, 60), (-90, 70), (-130, 70)],
    [(-17, 15), (-16, 28), (-6, 35), (10, 37), (32, 31), (43, 11), (51, 11), (40, -5), (40, -16), (32, -28),
     (19, -35), (12, -17), (9, 3), (-8, 5)],
    [(-9, 37), (-9, 43), (-1, 47), (5, 53), (10, 57), (6, 62), (25, 71), (50, 68), (50, 45), (28, 41), (20, 38), (12, 43), (0, 38)],
    [(-55, 60), (-22, 70), (-20, 82), (-60, 82), (-70, 76)],
    [(-180, -90), (-180, -72), (-60, -66), (0, -70), (180, -68), (180, -90)],
]


def astros():
    n = 640
    eixo = (np.arange(n) + .5) / n * 2 - 1
    x, y = np.meshgrid(eixo, -eixo)
    d2 = x * x + y * y
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lat0, lon0 = np.radians(-4), np.radians(-42)              # de frente para o Brasil
    lat = np.degrees(np.arcsin(np.clip(y * np.cos(lat0) + z * np.sin(lat0), -1, 1)))
    lon = np.degrees(lon0 + np.arctan2(x, z * np.cos(lat0) - y * np.sin(lat0)))
    mapa = Image.new("L", (1440, 720))
    dm = ImageDraw.Draw(mapa)
    for t in TERRAS:
        dm.polygon([((lo + 180) * 4, (90 - la) * 4) for lo, la in t], fill=255)
    terra = np.array(mapa)[np.clip((90 - lat) * 4, 0, 719).astype(int), ((lon + 180) * 4).astype(int) % 1440] > 0
    onda = (np.sin(lat * .19 + lon * .05) + np.sin(lon * .11 - lat * .07 + 2) + np.sin((lat + lon) * .23) * .6)
    cor = np.where(terra[..., None], (52, 158, 72), (24, 92, 200)).astype(float)
    cor[terra & (np.abs(lat - 22) < 9)] = (206, 170, 96)
    cor[terra & ((lat > 62) | (lat < -62))] = (238, 244, 252)
    cor[onda > 1.55] = (232, 240, 250)
    luz = np.clip(.18 + 1.05 * (-.5 * x + .45 * y + .74 * z), .14, 1.15)
    img = np.dstack([np.clip(cor * luz[..., None], 0, 255), (d2 < 1) * 255]).astype(np.uint8)
    Image.fromarray(img).save(FOTOS / "terra.png")
    cinza = np.full((n, n), 214.)
    for cx, cy, r in ((-.35, .3, .2), (.3, .1, .26), (-.1, -.4, .17), (.45, -.45, .12), (.1, .6, .13), (-.6, -.15, .12)):
        cinza[(x - cx) ** 2 + (y - cy) ** 2 < r * r] = 168
    c = np.clip(cinza * np.clip(.25 + .95 * (-.4 * x + .4 * y + .8 * z), .2, 1.1), 0, 255)
    Image.fromarray(np.dstack([c, c * .97, c * .86, (d2 < 1) * 255]).astype(np.uint8)).save(FOTOS / "lua.png")


if __name__ == "__main__":
    noel()
    caixas()
    rena()
    treno()
    astros()
    print("Prontas:", ", ".join(sorted(p.name for p in FOTOS.glob("*.png"))))
