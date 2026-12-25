"""Gera index.html e cena.js, o cartão de Natal em ASCII animado.

    cartas.json   mensagens e presentes de cada amigo; o site lê na hora, não precisa rodar nada
    recados.json  recados que passam no céu, com nome e texto; o site também lê na hora
    site.json     frases do site, músicas, temas, fotos, horário dos presentes
    modelo.html   a página        estilo.css   o visual        script.js   as animações
    cena.js       desenhos prontos, feito por este programa (não editar)

Depois de mudar site.json, modelo.html, estilo.css, script.js ou uma foto:  python gerar.py
Amigo novo: uma linha em "amigos" de site.json e as mensagens dele, com o mesmo nome, em cartas.json.
Opcionais em site.json: "tema" (natal ou um de TEMAS), "musica" (código do vídeo no YouTube), "musica_nome"
e "presente": {"boneco", "item"} e, se quiser, "jogo" (roleta, cartas, copos, mapa, placar ou cartaz) com
"opcoes". Na roleta, cada opção é "raridade|peso|nome": o peso é a chance.
O link index.html#fulano já abre a carta dele.
Precisa só de Pillow. As fotos recortadas da cena saem de recortar.py, a árvore, de arvore.py, e o anjo
do envelope da Isa, de anjo.py; os selos dos outros, de selos.py,
e os bonequinhos dos presentes, de bonecos.py.
"""
import base64
import hashlib
import io
import json
import math
import random
import re
import unicodedata
from html import escape
from pathlib import Path

from PIL import Image, ImageOps

import arvore

PASTA = Path(__file__).resolve().parent
# A cena usa coordenadas de desenho; cada caractere cobre CW x CH unidades.
CW, CH = 9, 15
TEMAS = {"grunge": "fotos/anjo.png"} | {   # selo de cada tema; as cores ficam em modelo.html
    t: f"fotos/selo_{t}.png" for t in ("vazio", "celeste", "bomba", "torre", "besouro", "relogio", "foguete",
                                       "faroeste", "lobo")}
X0, X1, Y1 = -2160, 2700, 1800
CEU = (5, 7, 14)
BASE = 1010                      # chão da árvore
rnd = random.Random(25)



def mistura(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def luz(cor, f):
    """f < 1 escurece, f > 1 clareia em direção ao branco."""
    return mistura((0, 0, 0), cor, f) if f <= 1 else mistura(cor, (255, 255, 255), f - 1)


def chao(x):
    return 1006 + 6 * math.sin(x / 170) + 4 * math.sin(x / 67 + 1)


def fundo(x, y):
    if y > chao(x):
        prof = (y - chao(x)) / 480
        f = 1 - .6 * min(1, prof) + .06 * math.sin(x / 60 + y / 25)
        for cx, cy, rx, ry in ((485, 1035, 330, 34), (815, 1165, 230, 30)):    # sombras
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1:
                f -= .28
        return rnd.choice("..:~'*" if prof > .3 else "*:oo*%"), luz((186, 204, 240), max(.2, f))
    if rnd.random() < .012:
        return rnd.choice("..'`*"), luz((150, 165, 205), rnd.uniform(.4, 1))
    return " ", CEU


def codificar(celulas):
    """Linhas de (letra, cor) viram texto, cores em 2 dígitos base 36 e paleta."""
    dig = "0123456789abcdefghijklmnopqrstuvwxyz"
    paleta, linhas, cores = {}, [], []
    for linha in celulas:
        cor_linha = ""
        for letra, cor in linha:
            chave = "#" + "".join(f"{max(0, min(255, round(v / 17) * 17)):02x}" for v in cor)
            n = paleta.setdefault(chave, len(paleta)) if letra != " " else 0
            cor_linha += dig[n // 36] + dig[n % 36]
        linhas.append("".join(c[0] for c in linha))
        cores.append(cor_linha)
    if len(paleta) > 1296:
        raise SystemExit("Paleta grande demais para 2 dígitos")
    return {"linhas": linhas, "cores": cores, "paleta": list(paleta) or ["#000000"]}


def camada(func, xa, ya, xb, yb):
    cam = codificar([[func(xa + (c + .5) * CW, ya + (r + .5) * CH) for c in range((xb - xa) // CW)]
                     for r in range((yb - ya) // CH)])
    return cam | {"x": xa, "y": ya, "cw": CW, "ch": CH}


def foto_ascii(im, colunas):
    """Foto (com transparência ou não) em caracteres; o escuro usa letras mais leves."""
    im = im.convert("RGBA")
    linhas = max(1, round(colunas * CW / CH * im.height / im.width))
    im = im.convert("RGBa").resize((colunas, linhas), Image.LANCZOS).convert("RGBA")
    rampa, celulas = ".:-=+*oO#%@", []
    for r in range(linhas):
        linha = []
        for c in range(colunas):
            *cor, alfa = im.getpixel((c, r))
            l = (.3 * cor[0] + .59 * cor[1] + .11 * cor[2]) / 256
            linha.append((rampa[int(l * len(rampa))], cor) if alfa > 110 else (" ", CEU))
        celulas.append(linha)
    return codificar(celulas)


def sprite(arquivo, x, base, largura, cw=4.5):
    """Foto recortada em pé na cena: x da esquerda, y do chão e largura."""
    cam = foto_ascii(Image.open(PASTA / arquivo), round(largura / cw))
    ch = cw * CH / CW
    return cam | {"x": x, "y": base - len(cam["linhas"]) * ch, "cw": cw, "ch": ch}


def boneco(nome):
    """Miniatura do presente, todas na mesma escala."""
    arquivo = f"fotos/boneco_{nome}.png"
    if not (PASTA / arquivo).exists():
        raise SystemExit(f"Boneco desconhecido em site.json: {nome}")
    return sprite(arquivo, 0, 0, Image.open(PASTA / arquivo).width * .45)


def carta(item):
    """Texto da carta, foto em ASCII e a foto de verdade embutida."""
    saida = {"titulo": item["titulo"], "texto": item["texto"]}
    if item.get("foto"):
        im = ImageOps.exif_transpose(Image.open(PASTA / item["foto"]))   # foto de celular vem deitada
        if im.mode in ("RGBA", "P"):
            im = im.convert("RGBA")
            im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im)
        im = im.convert("RGB")
        im.thumbnail((900, 900))
        buf = io.BytesIO()                       # regravar também tira o GPS e outros dados da foto
        im.save(buf, "JPEG", quality=82)
        saida["foto"] = item["foto"]
        FOTOS.setdefault(item["foto"], foto_ascii(im, 130) | {
            "cw": CW, "ch": CH, "x": 0, "y": 0,
            "jpg": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()})
    return saida


def apelido(nome):
    """Nome sem acento nem espaço, para o fim do link."""
    limpo = unicodedata.normalize("NFD", nome.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", limpo).strip("-")


def cartas_dos_amigos(amigos):
    for a in amigos:
        if a.get("tema", "natal") not in ("natal", *TEMAS):
            raise SystemExit(f"Tema desconhecido na carta de {a['nome']}: {a['tema']}")
        if a.get("musica") and not re.fullmatch(r"[\w-]{11}", a["musica"]):
            raise SystemExit(f"Código de música inválido na carta de {a['nome']}: {a['musica']}")
    saida = [carta(a) | {"nome": a["nome"], "link": apelido(a["nome"]), "tema": a.get("tema", "natal"),
                         "musica": a.get("musica", ""), "faixa": a.get("musica_nome", ""), "presente": a.get("presente")} for a in amigos]
    links = [a["link"] for a in saida]
    if "" in links or len(set(links)) < len(links):
        raise SystemExit(f"Dois amigos com o mesmo nome, ou nome vazio: {links}")
    return saida


def endereco_do_banco(url):
    """Endereço do Firebase Realtime Database; vazio deixa o recado só no WhatsApp."""
    url = url.strip().rstrip("/")
    if url and not re.fullmatch(r"https://[\w.-]+\.(firebaseio\.com|firebasedatabase\.app)|http://localhost:\d+", url):
        raise SystemExit(f"banco_de_recados não parece um endereço do Firebase: {url}")
    return url


FOTOS = {}


# Letras 5x5: cada linha é um número binário de 5 bits.
LETRAS = {
    "A": (14, 17, 31, 17, 17), "B": (30, 17, 30, 17, 30), "C": (15, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 30), "E": (31, 16, 30, 16, 31), "F": (31, 16, 30, 16, 16),
    "G": (15, 16, 19, 17, 15), "H": (17, 17, 31, 17, 17), "I": (31, 4, 4, 4, 31),
    "J": (7, 2, 2, 18, 12), "K": (17, 18, 28, 18, 17), "L": (16, 16, 16, 16, 31),
    "M": (17, 27, 21, 17, 17), "N": (17, 25, 21, 19, 17), "O": (14, 17, 17, 17, 14),
    "P": (30, 17, 30, 16, 16), "Q": (14, 17, 21, 18, 13), "R": (30, 17, 30, 18, 17),
    "S": (15, 16, 14, 1, 30), "T": (31, 4, 4, 4, 4), "U": (17, 17, 17, 17, 14),
    "V": (17, 17, 17, 10, 4), "W": (17, 17, 21, 27, 17), "X": (17, 10, 4, 10, 17),
    "Y": (17, 10, 4, 4, 4), "Z": (31, 2, 4, 8, 31), " ": (0,) * 5, "!": (4, 4, 4, 0, 4),
    "0": (14, 19, 21, 25, 14), "1": (4, 12, 4, 4, 14), "2": (30, 1, 14, 16, 31),
    "3": (30, 1, 14, 1, 30), "4": (18, 18, 31, 2, 2), "5": (31, 16, 30, 1, 30),
    "6": (14, 16, 30, 17, 14), "7": (31, 1, 2, 4, 4), "8": (14, 17, 14, 17, 14),
    "9": (14, 17, 15, 1, 14),
}


def letreiro(palavra):
    """Palavra em letras de ASCII, com neve na linha de cima."""
    limpa = unicodedata.normalize("NFD", palavra.upper()).encode("ascii", "ignore").decode()
    faltam = sorted(set(limpa) - set(LETRAS))
    if faltam:
        raise SystemExit(f"Sem desenho para estes caracteres no título: {faltam}")
    grade = [" ".join(f"{LETRAS[ch][i]:05b}" for ch in limpa).replace("0", " ") for i in range(5)]
    saida = []
    for i, linha in enumerate(grade):
        saida.append("".join(
            " " if ch == " " else "<i>#</i>" if i == 0 else "#"
            for j, ch in enumerate(linha)))
    return "\n".join(saida)


def ler(arquivo):
    try:
        return json.loads((PASTA / arquivo).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"{arquivo} tem um erro perto da linha {e.lineno}: confira vírgulas e aspas") from None


def juntar_textos(amigos, cartas):
    """Põe as mensagens de cartas.json em cada amigo; "texto" pode ser uma lista de parágrafos."""
    junto = lambda t, entre: entre.join(t) if isinstance(t, list) else t
    nomes = {a["nome"] for a in amigos}
    if nomes != set(cartas):
        raise SystemExit(f"Nomes diferentes entre site.json e cartas.json: {sorted(nomes ^ set(cartas))}")
    for a in amigos:
        c = cartas[a["nome"]]
        a["titulo"], a["texto"] = c["titulo"], junto(c["texto"], "\n\n")
        if a.get("presente"):
            p = c["presente"]
            a["presente"] |= {"vale": ""} | p | {"texto": junto(p["texto"], "\n")}


def main():
    dados = ler("site.json")
    presentes, amigos = dados["presentes"], dados.get("amigos", [])
    juntar_textos(amigos, ler("cartas.json"))
    if not 1 <= len(presentes) <= 6:
        raise SystemExit("A cena comporta de 1 a 6 presentes")
    vao = 900 / max(4, len(presentes))
    inicio = 540 - vao * len(presentes) / 2
    caixas = [sprite(f"fotos/caixa_{p['cor']}.png", inicio + i * vao + 6, 1322 + (i % 2) * 22, vao - 12)
              for i, p in enumerate(presentes)]
    cena = {
        "fundo": camada(fundo, X0, 0, X1, Y1), "arvore": sprite("fotos/arvore.png", arvore.X, arvore.Y + arvore.ALT, arvore.LARG),
        "base": BASE, "estrela": arvore.ESTRELA, "luzes": arvore.luzes(),
        "noel": sprite("fotos/noel.png", 598, 1185, 405), "caixas": caixas,
        "treno": sprite("fotos/treno.png", 0, 0, 380), "vazio": sprite("fotos/treno_vazio.png", 0, 0, 380),
        "rena": sprite("fotos/rena.png", 0, 0, 150), "terra": sprite("fotos/terra.png", 0, 0, 600, 6),
        "lua": sprite("fotos/lua.png", 0, 0, 200),
        "selos": {t: sprite(TEMAS[t], 0, 0, 450) for t in sorted({a.get("tema", "natal") for a in amigos} - {"natal"})},
        "bonecos": {b: boneco(b) for b in sorted({a["presente"]["boneco"] for a in amigos if a.get("presente")})},
        "cartas": [carta(dados["noel"])] + [carta(p) for p in presentes],
        "amigos": cartas_dos_amigos(amigos),
        "recados": ler("recados.json"), "fotos": FOTOS, "musica": dados.get("musica", ""),
        "fala": dados["fala_do_noel"], "nome": dados["nome_do_noel"],
        "banco": endereco_do_banco(dados.get("banco_de_recados", "")), "abrem": dados.get("presentes_abrem", ""),
    }
    desenhos = "// Feito por gerar.py. Não editar: as mensagens ficam em cartas.json.\nconst CENA = " \
        + json.dumps(cena, separators=(",", ":"), ensure_ascii=False) + ";\n"
    (PASTA / "cena.js").write_text(desenhos, encoding="utf-8")
    # muda o endereço dos arquivos quando eles mudam, para o navegador não usar os antigos
    versao = hashlib.sha256(b"".join((PASTA / f).read_bytes() for f in ("cena.js", "script.js", "estilo.css")))
    titulo = dados["titulo"]
    trocas = {
        "%%TITULO%%": escape(" ".join(titulo).capitalize()),
        "%%LETREIRO%%": "".join(f"<pre>{letreiro(p)}</pre>" for p in titulo),
        "%%COLUNAS%%": str(max(len(p) for p in titulo) * 6 - 1),
        "%%MENSAGEM%%": escape(dados["mensagem"]),
        "%%DICA%%": escape(dados["dica_com_cartas" if amigos else "dica"]),
        "%%VERSAO%%": versao.hexdigest()[:8],
    }
    html = (PASTA / "modelo.html").read_text(encoding="utf-8")
    for marca, valor in trocas.items():
        html = html.replace(marca, valor)
    destino = PASTA / "index.html"
    destino.write_text(html, encoding="utf-8")
    for f in (destino, PASTA / "cena.js"):
        print(f"{f}  ({f.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
