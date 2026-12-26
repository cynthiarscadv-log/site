#!/usr/bin/env python3
"""Gera a arte 1080x1080 do Instagram da CRSC a partir de um item de noticias.json.

Uso: python3 claude/arte_instagram.py item.json post-AAAA-MM-DD-id.png
Requer Pillow e as fontes DejaVu Sans. Falha (código 1) se o texto não couber.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LADO, MARGEM = 1080, 80
LARGURA = LADO - 2 * MARGEM
FUNDO, OURO, BRANCO = (16, 30, 51), (201, 165, 75), (255, 255, 255)
CLARO, CINZA = (216, 222, 232), (154, 168, 192)
LIMITE = 880  # o rodapé começa logo abaixo
FONTES = Path("/usr/share/fonts/truetype/dejavu")


def fonte(tam, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONTES / nome), tam)


def quebrar(texto, f):
    linhas, atual = [], ""
    for palavra in texto.split():
        if f.getlength(palavra) > LARGURA:
            raise ValueError(f"palavra larga demais: {palavra}")
        teste = f"{atual} {palavra}".strip()
        if f.getlength(teste) <= LARGURA:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    return linhas + [atual] if atual else linhas


def montar(item):
    """Escolhe o maior tamanho de letra em que todo o texto cabe."""
    for t in range(56, 35, -2):
        c = max(24, round(t * 32 / 56))
        ft, fc, fu = fonte(t, True), fonte(c), fonte(30, True)
        try:
            unidade = quebrar(item["unidade"].upper(), fu)
            titulo = quebrar(item["titulo"], ft)
            resumo = quebrar(item["resumo"], fc)
        except ValueError:
            continue
        pt, pc = round(t * 72 / 56), round(c * 46 / 32)
        y_regua = 134 + 38 * (len(unidade) - 1)
        y_titulo = y_regua + 46
        y_resumo = y_titulo + pt * len(titulo) + 35
        if y_resumo + pc * len(resumo) <= LIMITE:
            return unidade, titulo, resumo, fu, ft, fc, pt, pc, y_regua, y_titulo, y_resumo
    raise ValueError("o texto não cabe na arte; encurte o título ou o resumo")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    item = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    try:
        un, ti, re, fu, ft, fc, pt, pc, yr, yt, ys = montar(item)
    except ValueError as erro:
        sys.exit(f"Erro: {erro}")
    img = Image.new("RGB", (LADO, LADO), FUNDO)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, LADO, 14), fill=OURO)
    for i, linha in enumerate(un):
        d.text((MARGEM, 80 + 38 * i), linha, font=fu, fill=OURO)
    d.rectangle((MARGEM, yr, 300, yr + 3), fill=OURO)
    for i, linha in enumerate(ti):
        d.text((MARGEM, yt + pt * i), linha, font=ft, fill=BRANCO)
    for i, linha in enumerate(re):
        d.text((MARGEM, ys + pc * i), linha, font=fc, fill=CLARO)
    data = "/".join(reversed(item["data"].split("-")))
    rodape = f"Fonte: {item['fonte']} ({data})"
    tam = 27
    while fonte(tam).getlength(rodape) > LARGURA and tam > 16:
        tam -= 1
    if fonte(tam).getlength(rodape) > LARGURA:
        sys.exit("Erro: o nome da fonte não cabe na arte")
    d.text((MARGEM, 900), rodape, font=fonte(tam), fill=CLARO)
    d.text((MARGEM, 960), "CRSC Logística Penal", font=fonte(32, True), fill=OURO)
    d.text((MARGEM, 1006), "cynthiarscadv-log.github.io/site", font=fonte(23), fill=CINZA)
    img.save(sys.argv[2])


if __name__ == "__main__":
    main()
