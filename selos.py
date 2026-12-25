"""Desenha os selos dos envelopes em fotos/selo_*.png. Desenhos próprios, inspirados no gosto de cada amigo."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

L, A = 1200, 860
PRETO = (14, 10, 18)


def novo():
    im = Image.new("RGBA", (L, A))
    return im, ImageDraw.Draw(im)


def espelhar(im):
    """Repete o lado esquerdo no direito."""
    im.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT))


def gorro(d, x, y, t=1.0):
    """Gorro de Natal com a barra centrada em x, y."""
    p = lambda a, b: (x + a * t, y + b * t)
    d.polygon([p(-66, 0), p(-48, -70), p(6, -112), p(82, -84), p(108, -34), p(66, -46), p(58, 0)], fill=(222, 28, 50))
    d.rounded_rectangle((*p(-76, -18), *p(76, 16)), 14 * t, fill="white")
    d.ellipse((*p(82, -46), *p(130, 2)), fill="white")


def fita(d, pontos, r0, r1, cor):
    """Traço grosso que afina de r0 para r1 seguindo os pontos."""
    n = len(pontos) - 1
    for i in range(n * 30 + 1):
        k = min(i // 30, n - 1); f = i / 30 - k; g = i / (n * 30)
        x = pontos[k][0] + (pontos[k + 1][0] - pontos[k][0]) * f
        y = pontos[k][1] + (pontos[k + 1][1] - pontos[k][1]) * f
        r = r0 + (r1 - r0) * g
        d.ellipse((x - r, y - r, x + r, y + r), fill=cor)


def arco(cx, cy, rx, ry, a, b, n=16):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def vazio():
    """Asas de lâmina roxas e um cristal aceso no meio."""
    im, d = novo()
    for ang, comp, larg in ((-150, 470, 62), (-172, 500, 66), (166, 440, 60), (144, 340, 50)):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        def p(u, v):
            v += 70 * math.sin(u / comp * 2.6) * (-1 if ang < 0 else 1)
            return 520 + u * c - v * s, 440 + u * s + v * c
        for g, cor in ((1.35, (255, 92, 230)), (1, (92, 42, 160)), (.45, (150, 92, 226))):
            borda = [(u * comp / 20, larg * g * (1 - u / 20) ** .6 * min(1, .35 + u / 7)) for u in range(21)]
            d.polygon([p(u, v) for u, v in borda] + [p(u, -v) for u, v in reversed(borda)], fill=cor)
        for u in (.3, .5, .68):
            x, y = p(u * comp, 0)
            d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 170, 250))
    espelhar(im)
    d.polygon([(600, 160), (720, 420), (600, 800), (480, 420)], fill=(255, 92, 230))
    d.polygon([(600, 200), (694, 420), (600, 748), (506, 420)], fill=(48, 18, 92))
    d.polygon([(600, 200), (600, 748), (506, 420)], fill=(86, 40, 150))
    d.polygon(arco(600, 420, 84, 58, 180, 360) + arco(600, 420, 84, 58, 0, 180), fill=(255, 214, 255))
    d.ellipse((562, 378, 638, 462), fill=(226, 52, 200)); d.ellipse((586, 386, 614, 454), fill=PRETO)
    gorro(d, 600, 188, 1.15)
    return im


def celeste():
    """Asas douradas e uma espada em chamas."""
    im, d = novo()
    for y0, ang0, n, comp in ((330, 196, 9, 440), (470, 172, 7, 330)):
        for fila, (k, cor) in enumerate(((1, (214, 150, 28)), (.7, (244, 196, 70)), (.42, (255, 236, 168)))):
            for i in range(n):
                a = math.radians(ang0 + 20 - i * 11); c, s = math.cos(a), math.sin(a); m = comp * k * (1 - i * .055)
                p = lambda u, v: (560 - i * 4 + u * c - v * s, y0 + i * 14 + u * s + v * c)
                d.polygon([p(0, -14), p(m * .7, -27), p(m, 0), p(m * .7, 27), p(0, 14)], fill=cor, outline=(128, 78, 8), width=5)
    espelhar(im)
    chama = [(600, 850), (520, 740), (548, 690), (498, 600), (540, 560), (506, 450), (694, 450), (660, 560), (704, 610), (654, 690), (682, 742)]
    d.polygon(chama, fill=(240, 92, 24))
    d.polygon([(600, 830), (550, 720), (566, 460), (634, 460), (650, 720)], fill=(255, 206, 74))
    d.polygon([(566, 380), (634, 380), (630, 720), (600, 800), (570, 720)], fill=(250, 252, 255), outline=(110, 90, 70), width=6)
    d.line((600, 390, 600, 740), fill=(150, 170, 200), width=9)
    d.polygon([(450, 330), (600, 350), (750, 330), (770, 372), (600, 400), (430, 372)], fill=(246, 190, 52), outline=(110, 66, 6), width=6)
    d.rectangle((580, 220, 620, 350), fill=(126, 34, 40)); d.ellipse((568, 336, 632, 400), fill=(70, 170, 240), outline=(110, 66, 6), width=6)
    d.ellipse((562, 166, 638, 242), fill=(246, 190, 52), outline=(110, 66, 6), width=6)
    gorro(d, 600, 168, 1.1)
    return im


def bomba():
    """Bomba-relógio marcando 12:00 no centro de uma mira."""
    im, d = novo()
    verde = (74, 226, 70)
    d.ellipse((190, 40, 1010, 858), outline=PRETO, width=40); d.ellipse((202, 52, 998, 846), outline=verde, width=18)
    for a, b in (((60, 450), (330, 450)), ((870, 450), (1140, 450))):
        d.line((*a, *b), fill=PRETO, width=40); d.line((*a, *b), fill=verde, width=18)
    for i in range(6):
        x = 330 + i * 92
        d.rounded_rectangle((x, 250, x + 84, 730), 22, fill=(196, 66, 40), outline=PRETO, width=8)
    d.rectangle((318, 300, 894, 344), fill=(44, 44, 50)); d.rectangle((318, 640, 894, 684), fill=(44, 44, 50))
    fita(d, arco(420, 250, 90, 70, 180, 360), 10, 10, (250, 214, 40)); fita(d, arco(780, 250, 90, 70, 180, 360), 10, 10, (60, 130, 250))
    d.rounded_rectangle((400, 330, 806, 660), 24, fill=(58, 64, 52), outline=PRETO, width=10)
    d.rectangle((430, 360, 776, 494), fill=(14, 26, 10))
    fonte = ImageFont.load_default(128)
    d.text((603, 426), "12:00", font=fonte, fill=(255, 60, 40), anchor="mm", stroke_width=4, stroke_fill=(255, 60, 40))
    for r in range(2):
        for c in range(5):
            d.rounded_rectangle((436 + c * 68, 522 + r * 62, 488 + c * 68, 568 + r * 62), 8, fill=(206, 206, 190))
    gorro(d, 603, 246, 1.5)
    return im


def torre():
    """Torre torta com um olho aceso, entre cartas de baralho."""
    im, d = novo()
    for ang, dx, cor, sinal in ((24, -350, (190, 52, 36), "chama"), (10, -215, (60, 140, 84), "escudo")):
        carta = Image.new("RGBA", (230, 330)); c = ImageDraw.Draw(carta)
        c.rounded_rectangle((0, 0, 229, 329), 26, fill=(238, 218, 170), outline=PRETO, width=10); c.rectangle((26, 60, 203, 200), fill=cor)
        c.ellipse((-4, -4, 66, 66), fill=(255, 190, 60), outline=PRETO, width=8)
        if sinal == "chama":
            c.polygon([(115, 70), (160, 140), (138, 192), (92, 192), (70, 140), (98, 128)], fill=(255, 206, 74))
        else:
            c.polygon([(66, 80), (164, 80), (156, 150), (115, 192), (74, 150)], fill=(220, 236, 250))
        for y in (228, 258, 288):
            c.line((34, y, 196, y), fill=(120, 92, 60), width=9)
        g = carta.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(g, (600 + dx - g.width // 2, 560 - g.height // 2 + (26 if ang > 12 else 0)))
    espelhar(im)
    d.polygon([(440, 856), (478, 610), (452, 590), (500, 400), (478, 376), (530, 226), (600, 60), (662, 216), (730, 380), (702, 404), (756, 596), (724, 616), (770, 856)], fill=PRETO)
    d.polygon([(462, 840), (498, 604), (478, 580), (520, 410), (502, 384), (548, 236), (600, 100), (644, 226), (706, 384), (682, 408), (732, 588), (702, 612), (748, 840)], fill=(82, 128, 140))
    d.polygon([(600, 100), (644, 226), (706, 384), (682, 408), (732, 588), (702, 612), (748, 840), (640, 840)], fill=(50, 86, 100))
    for y, a, b in ((250, 552, 650), (392, 512, 700), (596, 488, 724)):
        d.line((a, y, b, y), fill=PRETO, width=14)
    for x, y in ((560, 660), (640, 690), (540, 760), (660, 770), (550, 320), (640, 340)):
        d.rounded_rectangle((x - 18, y - 30, x + 18, y + 30), 16, fill=(255, 196, 74))
    d.polygon(arco(604, 490, 84, 60, 180, 360) + arco(604, 490, 84, 60, 0, 180), fill=(255, 226, 130), outline=PRETO, width=10)
    d.ellipse((566, 446, 642, 534), fill=(214, 52, 28)); d.ellipse((590, 458, 618, 522), fill=PRETO)
    gorro(d, 598, 166, 1.15)
    return im


def besouro():
    """Máscara pálida de inseto com galhada, ferrão atravessado e luzinhas."""
    im, d = novo()
    for (x0, y0), (x1, y1) in (((170, 790), (1010, 190)),):
        d.line((x0, y0, x1, y1), fill=PRETO, width=66); d.line((x0, y0, x1, y1), fill=(176, 194, 214), width=42); d.line((x0, y0, x1, y1), fill=(240, 246, 255), width=12)
    d.line((250, 640, 350, 770), fill=PRETO, width=52); d.line((254, 646, 346, 764), fill=(120, 142, 170), width=30)
    galhos = [[(520, 330), (440, 250), (330, 210), (250, 90)], [(400, 236), (380, 140), (420, 60)], [(330, 210), (230, 220), (160, 170)]]
    for r, cor in ((14, PRETO), (0, (236, 242, 250))):
        for g in galhos:
            fita(d, g, 34 + r, 10 + r, cor)
    espelhar(im)
    d = ImageDraw.Draw(im)
    corpo = arco(600, 470, 214, 220, 150, 390) + [(690, 730), (600, 800), (510, 730)]
    d.polygon(corpo, fill=(236, 242, 250), outline=PRETO, width=14)
    for l in (-1, 1):
        d.polygon([(600 + l * x, y) for x, y in ((44, 520), (96, 420), (158, 440), (162, 540), (110, 610), (56, 594))], fill=PRETO)
    d.line((600, 640, 600, 740), fill=(170, 186, 208), width=9)
    for x, y, r in ((120, 420, 22), (210, 520, 15), (1070, 480, 24), (980, 600, 16), (1000, 740, 20), (440, 820, 13)):
        d.ellipse((x - r * 2, y - r * 2, x + r * 2, y + r * 2), fill=(70, 120, 190)); d.ellipse((x - r, y - r, x + r, y + r), fill=(214, 240, 255))
    gorro(d, 600, 290, 1.45)
    return im


def rosa(d, x, y, r):
    for i in range(7):
        a = i * 2 * math.pi / 7
        cx, cy = x + math.cos(a) * r * .6, y + math.sin(a) * r * .6
        d.ellipse((cx - r * .52, cy - r * .52, cx + r * .52, cy + r * .52), fill=(206, 24, 52), outline=(84, 4, 20), width=7)
    d.ellipse((x - r * .55, y - r * .55, x + r * .55, y + r * .55), fill=(238, 52, 80), outline=(84, 4, 20), width=7)
    d.arc((x - r * .3, y - r * .3, x + r * .3, y + r * .3), 20, 300, fill=(84, 4, 20), width=9)


def relogio():
    """Relógio dourado com cara de demônia de bar: orelhas caídas, chifres, olho em espiral e em alvo, rosas e um copinho."""
    im, d = novo()
    cx, cy, ouro, rosa_claro = 600, 480, (226, 176, 70), (255, 138, 190)
    fita(d, [(470, 250), (400, 170), (400, 90), (450, 40)], 46, 8, PRETO); fita(d, [(470, 250), (404, 172), (406, 96), (446, 50)], 34, 3, (128, 124, 142))
    for f, cor in ((14, PRETO), (0, rosa_claro)):                    # orelha: larga embaixo, ponta branca
        fita(d, [(430, 230), (300, 280), (210, 420), (170, 580)], 44 + f, 86 + f, cor)
    fita(d, [(168, 590), (160, 650)], 82, 44, (255, 240, 248))
    fita(d, [(330, 296), (250, 420), (214, 540)], 12, 40, (214, 78, 140))
    espelhar(im)
    for i in range(24):
        a = i * math.pi / 12
        d.line((cx + 290 * math.cos(a), cy + 290 * math.sin(a), cx + 338 * math.cos(a), cy + 338 * math.sin(a)), fill=ouro, width=40)
    d.ellipse((cx - 312, cy - 312, cx + 312, cy + 312), fill=ouro, outline=(92, 56, 8), width=10)
    d.ellipse((cx - 262, cy - 262, cx + 262, cy + 262), fill=(24, 10, 18), outline=(92, 56, 8), width=8)
    for i in range(12):
        a = i * math.pi / 6; r = 212
        d.line((cx + r * math.sin(a), cy - r * math.cos(a), cx + 244 * math.sin(a), cy - 244 * math.cos(a)), fill=(255, 224, 140), width=24 if i % 3 == 0 else 13)
    for x, cor in ((cx - 112, (214, 222, 226)), (cx + 112, (255, 92, 160))):
        d.ellipse((x - 74, cy - 92, x + 74, cy + 56), fill=cor)
    x, y = cx - 112, cy - 18                                          # espiral
    d.line([(x + (6 + i * 1.15) * math.cos(i * .3), y + (6 + i * 1.15) * math.sin(i * .3)) for i in range(50)], fill=PRETO, width=13, joint="curve")
    x = cx + 112                                                      # alvo
    d.ellipse((x - 48, y - 48, x + 48, y + 48), outline="white", width=13); d.ellipse((x - 17, y - 17, x + 17, y + 17), fill="white")
    for a, r, larg in ((-7, 200, 13), (9, 150, 19)):
        a = math.radians(a); x, y = math.sin(a), -math.cos(a)
        d.polygon([(cx - y * larg, cy + x * larg), (cx + x * r, cy + y * r), (cx + y * larg, cy - x * larg), (cx - x * 30, cy - y * 30)], fill=(240, 40, 66))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(255, 224, 140))
    d.line(arco(cx, cy + 60, 104, 84, 12, 168), fill=(255, 158, 202), width=18, joint="curve")
    for x, y, r in ((330, 730, 104), (462, 796, 62)):
        rosa(d, x, y, r)
    d.polygon([(790, 570), (1010, 570), (978, 850), (822, 850)], fill=(250, 240, 250), outline=PRETO, width=12)
    d.polygon([(812, 640), (988, 640), (968, 806), (832, 806)], fill=(255, 92, 160))
    d.polygon([(812, 640), (988, 640), (984, 676), (816, 676)], fill=(255, 176, 212))
    d.line((840, 600, 852, 790), fill="white", width=14)
    gorro(d, 600, 182, 1.45)
    return im


def foguete():
    """Carrinho com turbo, guitarra no lugar do aerofólio e uma bola gigante."""
    im, d = novo()
    for y, comp, cor, r in ((600, 40, (240, 74, 20), 74), (600, 110, (255, 168, 40), 50), (600, 170, (255, 244, 190), 26)):
        d.polygon([(330, y - r), (comp, y - r * .5), (comp + 70, y), (comp - 20 if comp > 40 else 0, y + r * .3), (330, y + r)], fill=cor)
    d.ellipse((806, 60, 1190, 444), fill=(206, 214, 226), outline=PRETO, width=14)
    for k in range(6):
        a = k * math.pi / 3 + .3
        d.line((998 + 78 * math.cos(a), 252 + 78 * math.sin(a), 998 + 184 * math.cos(a), 252 + 184 * math.sin(a)), fill=(84, 96, 118), width=16)
    d.polygon([(998 + 82 * math.cos(k * math.pi / 3 + .3), 252 + 82 * math.sin(k * math.pi / 3 + .3)) for k in range(6)], fill=(84, 96, 118))
    fita(d, [(330, 400), (650, 250)], 17, 14, PRETO); fita(d, [(330, 400), (650, 250)], 9, 7, (226, 178, 110))
    d.polygon([(626, 226), (690, 196), (716, 240), (654, 282)], fill=(226, 178, 110), outline=PRETO, width=8)
    d.polygon([(130, 380), (270, 372), (330, 330), (390, 404), (320, 440), (300, 540), (220, 470), (120, 500), (190, 430)], fill=(206, 20, 26), outline=PRETO, width=12)
    d.line((238, 426, 330, 398), fill="white", width=14)
    d.polygon([(280, 660), (290, 500), (440, 470), (540, 370), (740, 370), (850, 490), (1050, 540), (1090, 680), (280, 690)], fill=(36, 118, 246), outline=PRETO, width=14)
    d.polygon([(550, 480), (590, 402), (714, 402), (784, 486)], fill=(190, 230, 255), outline=PRETO, width=10)
    d.polygon([(330, 600), (1066, 600), (1084, 660), (320, 664)], fill=(255, 122, 28))
    d.rectangle((280, 540, 336, 660), fill=(90, 96, 110), outline=PRETO, width=8)
    for x in (450, 920):
        d.ellipse((x - 112, 590, x + 112, 814), fill=PRETO); d.ellipse((x - 62, 640, x + 62, 764), fill=(214, 222, 234)); d.ellipse((x - 24, 678, x + 24, 726), fill=(255, 122, 28))
    gorro(d, 640, 366, 1.25)
    return im


def faroeste():
    """Pôr do sol dividido: deserto com cacto de um lado, praia com palmeira e flamingo do outro, e chapéu de caubói."""
    im, d = novo()
    cx, cy, r = 600, 480, 350
    sol = Image.new("RGBA", (L, A)); s = ImageDraw.Draw(sol)
    faixas = ((cy - r, (92, 34, 120)), (270, (190, 44, 120)), (370, (246, 84, 110)), (460, (255, 140, 70)), (540, (255, 196, 84)), (630, (40, 20, 40)))
    for (y, cor), y2 in zip(faixas, [f[0] for f in faixas[1:]] + [cy + r]):
        s.rectangle((0, y, L, y2), fill=cor)
    s.rectangle((0, 0, 600, 270), fill=(120, 20, 24)); s.rectangle((0, 270, 600, 370), fill=(176, 34, 26)); s.rectangle((0, 370, 600, 460), fill=(220, 74, 30))
    s.ellipse((480, 410, 720, 650), fill=(255, 238, 170))
    s.polygon([(240, 640), (300, 520), (400, 520), (430, 600), (520, 600), (560, 650)], fill=(104, 28, 22))
    s.rectangle((0, 630, 600, A), fill=(66, 22, 18)); s.rectangle((600, 630, L, A), fill=(24, 92, 128))
    for i, y in enumerate((670, 720, 770)):
        s.line((640 + i * 20, y, 900 - i * 50, y), fill=(255, 150, 170), width=12)
    disco = Image.new("L", (L, A), 0); ImageDraw.Draw(disco).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    d.ellipse((cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26), fill=PRETO); d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(236, 190, 110))
    im.paste(sol, (0, 0), disco); d = ImageDraw.Draw(im)
    for f, cor in ((12, PRETO), (0, (58, 132, 62))):                 # cacto
        fita(d, [(300, 800), (300, 400)], 46 + f, 42 + f, cor)
        fita(d, [(300, 640), (190, 630), (180, 500)], 28 + f, 26 + f, cor); fita(d, [(300, 570), (404, 560), (412, 450)], 26 + f, 24 + f, cor)
    for y in range(430, 780, 60):
        d.line((290, y, 290, y + 30), fill=(150, 210, 120), width=9)
    fita(d, [(960, 810), (930, 640), (880, 470), (884, 350)], 34, 22, PRETO); fita(d, [(960, 810), (930, 640), (880, 470), (884, 350)], 22, 12, (150, 92, 52))
    for x, y in ((700, 330), (740, 230), (880, 190), (1030, 240), (1070, 350)):
        m = ((884 + x) / 2, min(340, y) - 26)
        fita(d, [(884, 346), m, (x, y + 40)], 34, 10, PRETO); fita(d, [(884, 346), m, (x, y + 40)], 22, 3, (34, 170, 110))
    for f, cor in ((11, PRETO), (0, (255, 120, 170))):               # flamingo
        fita(d, [(744, 800), (744, 690)], 9 + f, 9 + f, cor)
        d.ellipse((670 - f, 590 - f, 830 + f, 700 + f), fill=cor)
        fita(d, [(690, 640), (640, 580), (690, 520), (668, 460)], 20 + f, 17 + f, cor); d.ellipse((636 - f, 428 - f, 700 + f, 488 + f), fill=cor)
    d.polygon([(642, 446), (600, 476), (616, 506), (650, 480)], fill=PRETO); d.ellipse((660, 444, 674, 458), fill=PRETO)
    aba = arco(600, 150, 300, 66, 0, 180) + arco(600, 150, 300, 24, 180, 360)
    d.polygon(aba, fill=(120, 74, 40), outline=PRETO, width=12)      # chapéu com barra de Noel
    d.polygon([(450, 164), (470, 40), (530, 12), (600, 40), (670, 12), (730, 40), (750, 164)], fill=(150, 96, 54), outline=PRETO, width=12)
    d.polygon([(452, 116), (748, 116), (752, 172), (448, 172)], fill=(222, 28, 50)); d.rounded_rectangle((440, 158, 760, 186), 14, fill="white")
    d.ellipse((706, 96, 772, 162), fill="white")
    return im


def lobo():
    """Cabeça de lobo com olhos verdes acesos, duas luas e katanas cruzadas."""
    im, d = novo()
    for x, y, r, cor in ((250, 200, 130, (206, 178, 132)), (400, 96, 60, (168, 120, 88))):
        d.ellipse((x - r, y - r, x + r, y + r), fill=cor, outline=PRETO, width=10)
    d.ellipse((190, 150, 240, 200), fill=(176, 146, 102)); d.ellipse((270, 230, 310, 270), fill=(176, 146, 102))
    for sx in (-1, 1):                                                # katanas
        g = lambda pts: [(600 + sx * x, y) for x, y in pts]
        lam = g([(-430, 830), (-150, 610), (250, 270), (500, 30)])
        fita(d, lam, 30, 14, PRETO); fita(d, lam, 19, 5, (224, 232, 238))
        cabo = g([(-330, 752), (-500, 852)])
        fita(d, cabo, 34, 34, PRETO); fita(d, cabo, 22, 22, (150, 34, 34))
        d.line(g([(-372, 676), (-268, 806)]), fill=PRETO, width=46); d.line(g([(-364, 686), (-276, 796)]), fill=(224, 170, 60), width=26)
    lado = Image.new("RGBA", (L, A)); e = ImageDraw.Draw(lado)
    cinza, claro, escuro = (92, 104, 124), (176, 186, 198), (52, 58, 76)
    e.polygon([(600, 250), (500, 250), (400, 60), (350, 270), (300, 420), (220, 450), (290, 510), (230, 580), (330, 600), (310, 680), (420, 680), (500, 790), (600, 830)], fill=cinza, outline=PRETO, width=14)
    e.polygon([(470, 260), (404, 120), (374, 280), (400, 330)], fill=(120, 40, 56))
    e.polygon([(300, 420), (400, 470), (340, 560), (420, 610), (400, 680), (500, 780), (600, 830), (600, 620), (520, 560), (470, 480)], fill=claro)
    e.polygon([(600, 250), (540, 300), (560, 420), (600, 460)], fill=escuro)
    e.polygon([(600, 460), (540, 500), (510, 650), (540, 700), (600, 700)], fill=(206, 212, 220))
    e.polygon([(396, 400), (536, 470), (520, 510), (430, 490)], fill=(30, 90, 40)); e.polygon([(414, 418), (524, 474), (510, 498), (440, 480)], fill=(120, 255, 90))
    e.ellipse((478, 462, 498, 492), fill=PRETO); e.polygon([(380, 372), (546, 448), (540, 470), (376, 400)], fill=escuro)
    e.polygon([(600, 590), (540, 590), (560, 640), (600, 660)], fill=PRETO)
    e.polygon([(600, 690), (490, 680), (440, 660), (510, 760), (600, 780)], fill=(120, 20, 36))
    for x in (470, 520, 566):
        e.polygon([(x - 18, 680), (x + 18, 688), (x, 736)], fill="white")
    im.alpha_composite(lado); im.alpha_composite(lado.transpose(Image.FLIP_LEFT_RIGHT))
    d = ImageDraw.Draw(im)
    for x, y, r in ((170, 640, 20), (120, 520, 13), (1050, 560, 22), (1100, 440, 14), (980, 250, 16)):
        d.ellipse((x - r * 2, y - r * 2, x + r * 2, y + r * 2), fill=(40, 130, 50)); d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 255, 130))
    gorro(d, 600, 262, 1.5)
    return im


SELOS = {"vazio": vazio, "celeste": celeste, "bomba": bomba, "torre": torre, "besouro": besouro, "relogio": relogio, "foguete": foguete, "faroeste": faroeste, "lobo": lobo}

if __name__ == "__main__":
    for nome, func in SELOS.items():
        im = func()
        im.crop(im.getbbox()).save(Path(__file__).with_name("fotos") / f"selo_{nome}.png")
    print("selos:", ", ".join(SELOS))
