#!/usr/bin/env python3
"""Gera feed.xml (RSS 2.0) a partir de noticias.json.

Cada notícia vira um item com link para a própria notícia no site
(âncora #id), para que ferramentas como Zapier/Make publiquem no LinkedIn
levando o leitor ao site da CRSC.
"""
import json
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

SITE = "https://www.crsclogisticapenal.com.br/"
RAIZ = Path(__file__).resolve().parent.parent
BRT = timezone(timedelta(hours=-3))


def data_rfc822(d):
    try:
        dt = datetime.strptime(d, "%Y-%m-%d").replace(hour=9, tzinfo=BRT)
    except (TypeError, ValueError):
        dt = datetime.now(BRT)
    return format_datetime(dt)


def main():
    dados = json.loads((RAIZ / "noticias.json").read_text(encoding="utf-8"))
    itens = [i for i in dados.get("itens", []) if i.get("titulo") and i.get("id")]
    itens.sort(key=lambda i: (i.get("data") or "", i.get("id")), reverse=True)
    itens = itens[:12]  # mesmo limite exibido no site

    partes = []
    for i in itens:
        link = SITE + "#" + i["id"]
        fonte = i.get("fonte") or "fonte original"
        desc = (i.get("resumo") or "").strip()
        desc = f"{desc} Fonte: {fonte}." if desc else f"Fonte: {fonte}."
        cat = f"<category>{escape(i['unidade'])}</category>" if i.get("unidade") else ""
        partes.append(
            "    <item>\n"
            f"      <title>{escape(i['titulo'])}</title>\n"
            f"      <link>{escape(link)}</link>\n"
            f"      <guid isPermaLink=\"false\">{escape(i['id'])}</guid>\n"
            f"      <pubDate>{data_rfc822(i.get('data'))}</pubDate>\n"
            f"      {cat}\n"
            f"      <description>{escape(desc)}</description>\n"
            "    </item>"
        )

    atualizado = data_rfc822(dados.get("atualizado"))
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>CRSC Logística Penal — Notícias para a advocacia criminal</title>\n"
        f"    <link>{SITE}</link>\n"
        f'    <atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>\n'
        "    <description>Decisões e notícias de execução penal e da SAP selecionadas pela CRSC Logística Penal.</description>\n"
        "    <language>pt-BR</language>\n"
        f"    <lastBuildDate>{atualizado}</lastBuildDate>\n"
        + "\n".join(partes)
        + "\n  </channel>\n</rss>\n"
    )
    (RAIZ / "feed.xml").write_text(xml, encoding="utf-8")
    print(f"feed.xml gerado com {len(itens)} itens")


if __name__ == "__main__":
    main()
