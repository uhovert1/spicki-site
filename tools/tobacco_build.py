#!/usr/bin/env python3
"""Страница «Табаки в Spički сейчас»: spickibg.com/tabak/ (+ /tabak/sr/, /tabak/en/).

Данные — из учёта остатков (book.spickibg.com/api/public/tobacco): только названия вкусов в наличии,
отметки «мало» и «новинка» и топ-10 по расходу между ревизиями. Граммов, цен и закупок там нет.

Запуск из корня репозитория:
  python3 tools/tobacco_build.py               — взять данные с book.spickibg.com
  python3 tools/tobacco_build.py data.json     — взять данные из файла (для проверки)
Страницу пересобирает GitHub Action .github/workflows/tobacco.yml каждые 3 часа; коммит — только если данные изменились.
"""
import html, json, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import news_build as nb  # шапка, подвал, CTA и стили — как у новостей

ROOT = nb.ROOT
SITE = nb.SITE
API = "https://book.spickibg.com/api/public/tobacco"
LANGS = nb.LANGS
SUB = {"ru": "tabak/", "sr": "tabak/sr/", "en": "tabak/en/"}
UP = {"ru": "../", "sr": "../../", "en": "../../"}
URL = {l: f"{SITE}/{SUB[l]}" for l in LANGS}
BELGRADE = ZoneInfo("Europe/Belgrade")
e = lambda s: html.escape(str(s), quote=True)

T = {
    "ru": dict(
        crumb="Табаки", title="Табаки для кальяна в наличии — Spički, Белград",
        desc="Какие табаки для кальяна есть в Spički прямо сейчас: {n} вкусов от {b} брендов ({brands}). Список обновляется сам после каждой ревизии и закупки.",
        h1="Табаки в Spički сейчас",
        lead="Все вкусы, которые есть в кальянной Spički на Врачаре. Список обновляется автоматически из нашего учёта после каждой ревизии и закупки — можно выбрать вкус до визита.",
        stats="В наличии <b>{n}</b> вкусов от <b>{b}</b> брендов", updated="Обновлено", search="Найти вкус или бренд", nothing="Ничего не нашлось",
        top_h="Топ-10 вкусов", top_p="По фактическому расходу табака между ревизиями за последние {d} дней.",
        new_h="Новинки", new_p="Вкусы, которые появились у нас за последние 30 дней.",
        all_h="Все вкусы по брендам", low="мало", new="новинка", out="сейчас нет", flavors="вкусов",
        how_h="Как заказать вкус", how_p="Напишите вкус в пожеланиях при бронировании — кальянный мастер подготовит его к приходу. Или скажите на месте: мастер подберёт вкус и крепость под вашу компанию.",
        data_h="Откуда данные", data_p="Список строится из учёта остатков Spički: ревизии по государственной форме Obrazac popisa и закупки. Отметка «мало» значит, что пачка заканчивается — уточните у мастера. Граммы и цены мы не публикуем.",
        faq=[("Как часто обновляется список табаков?", "Автоматически: после каждой ревизии и каждой закупки, проверка — каждые три часа."),
             ("Что значит отметка «мало»?", "Табака этого вкуса осталось немного — к вечеру он может закончиться. Если хотите именно его, укажите вкус при бронировании."),
             ("Можно заказать определённый вкус заранее?", "Да. Напишите вкус в пожеланиях при онлайн-брони — кальянный мастер подготовит кальян к вашему приходу.")],
        js_n=["вкус", "вкуса", "вкусов"]),
    "sr": dict(
        crumb="Duvan", title="Duvan za nargile na stanju — Spički, Beograd",
        desc="Koji duvani za nargile su trenutno na stanju u Spički: {n} ukusa od {b} brendova ({brands}). Lista se sama ažurira posle svakog popisa i nabavke.",
        h1="Duvan u Spički sada",
        lead="Svi ukusi koje trenutno imamo u nargila baru Spički na Vračaru. Lista se automatski ažurira iz naše evidencije posle svakog popisa i nabavke — ukus možete izabrati pre dolaska.",
        stats="Na stanju <b>{n}</b> ukusa od <b>{b}</b> brendova", updated="Ažurirano", search="Pronađi ukus ili brend", nothing="Nema rezultata",
        top_h="Top 10 ukusa", top_p="Prema stvarnoj potrošnji duvana između popisa u poslednjih {d} dana.",
        new_h="Novo", new_p="Ukusi koji su stigli u poslednjih 30 dana.",
        all_h="Svi ukusi po brendovima", low="malo", new="novo", out="trenutno nema", flavors="ukusa",
        how_h="Kako naručiti ukus", how_p="Napišite ukus u napomeni pri rezervaciji — majstor za nargile će ga pripremiti za vaš dolazak. Ili recite na licu mesta: majstor će izabrati ukus i jačinu po meri vašeg društva.",
        data_h="Odakle su podaci", data_p="Lista se pravi iz evidencije zaliha Spički: popisi po zvaničnom obrascu (Obrazac popisa) i nabavke. Oznaka „malo” znači da se pakovanje bliži kraju — proverite kod majstora. Grame i cene ne objavljujemo.",
        faq=[("Koliko često se lista ažurira?", "Automatski: posle svakog popisa i svake nabavke, provera na svaka tri sata."),
             ("Šta znači oznaka „malo”?", "Tog ukusa je ostalo malo — do večeri može da nestane. Ako želite baš njega, navedite ga pri rezervaciji."),
             ("Mogu li unapred da naručim određeni ukus?", "Da. Napišite ukus u napomeni pri online rezervaciji — majstor će pripremiti nargilu za vaš dolazak.")],
        js_n=["ukus", "ukusa", "ukusa"]),
    "en": dict(
        crumb="Tobacco", title="Hookah tobacco in stock — Spički, Belgrade",
        desc="Which hookah tobacco flavours Spički has right now: {n} flavours from {b} brands ({brands}). The list updates itself after every stock count and delivery.",
        h1="Tobacco at Spički right now",
        lead="Every flavour we currently have at Spički hookah lounge in Vračar. The list updates automatically from our stock records after every count and delivery, so you can pick a flavour before you come.",
        stats="<b>{n}</b> flavours from <b>{b}</b> brands in stock", updated="Updated", search="Find a flavour or brand", nothing="Nothing found",
        top_h="Top 10 flavours", top_p="Based on actual tobacco usage between stock counts over the last {d} days.",
        new_h="New in", new_p="Flavours that arrived in the last 30 days.",
        all_h="All flavours by brand", low="low", new="new", out="out of stock", flavors="flavours",
        how_h="How to order a flavour", how_p="Add the flavour to the comment when you book online and our hookah master will have it ready when you arrive. Or just ask on the spot: the master will pick a flavour and strength for your group.",
        data_h="Where the data comes from", data_p="The list is built from Spički’s stock records: counts on the official Serbian form (Obrazac popisa) and deliveries. “Low” means the pack is running out — check with the hookah master. We do not publish grams or prices.",
        faq=[("How often is the list updated?", "Automatically: after every stock count and every delivery, checked every three hours."),
             ("What does “low” mean?", "There is only a little of that flavour left and it may run out by the evening. If you want it, mention it when you book."),
             ("Can I order a specific flavour in advance?", "Yes. Add the flavour to the comment when you book online and the hookah master will have your hookah ready when you arrive.")],
        js_n=["flavour", "flavours", "flavours"]),
}


def load(argv):
    if len(argv) > 1:
        return json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    req = urllib.request.Request(API, headers={"User-Agent": "spicki-site-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def check(d):
    if not isinstance(d.get("brands"), list) or not d["brands"]:
        nb.fail("tobacco_build: в данных нет вкусов — страницу не трогаю")
    n = sum(len(b["items"]) for b in d["brands"])
    if n < 10:
        nb.fail(f"tobacco_build: в наличии всего {n} вкусов — похоже на ошибку учёта, страницу не трогаю")
    return n


def cap(s):
    s = str(s).strip()
    return s[:1].upper() + s[1:]


def flavor_li(x, l, t, with_brand=False):
    ru = f' <span class="tb-ru">{e(x["nameRu"])}</span>' if l == "ru" and x.get("nameRu") and x["nameRu"].lower() != x["name"].lower() else ""
    badges = (f' <span class="tb-badge tb-new">{t["new"]}</span>' if x.get("isNew") else "") + \
             (f' <span class="tb-badge tb-low">{t["low"]}</span>' if x.get("low") else "") + \
             (f' <span class="tb-badge tb-low">{t["out"]}</span>' if x.get("out") else "")
    brand = f'<span class="tb-brand">{e(x["brand"])}</span> ' if with_brand and x.get("brand") else ""
    search = " ".join(filter(None, [x.get("brand"), x["name"], x.get("nameRu")])).lower()
    return f'<li data-s="{e(search)}">{brand}<span class="tb-name">{e(cap(x["name"]))}</span>{ru}{badges}</li>'


def page(d, l, n, upd):
    t, up = T[l], UP[l]
    brands = d["brands"]
    top_brands = ", ".join(b["brand"] for b in brands[:4] if b["brand"])
    desc = t["desc"].format(n=n, b=len(brands), brands=top_brands)
    hrefs = {k: ("./" if k == l else {("ru", "sr"): "sr/", ("ru", "en"): "en/", ("sr", "ru"): "../", ("en", "ru"): "../",
                                      ("sr", "en"): "../en/", ("en", "sr"): "../sr/"}[(l, k)]) for k in LANGS}
    upd_iso = upd.date().isoformat()
    new_items = [x for b in brands for x in b["items"] if x.get("isNew")]
    have = {(x["brand"], x["name"]) for b in brands for x in b["items"]}
    top = [dict(x, out=(x["brand"], x["name"]) not in have) for x in (d.get("top") or [])]
    ld = [{
        "@context": "https://schema.org", "@type": "WebPage", "name": t["h1"], "description": desc, "url": URL[l],
        "inLanguage": nb.HTML_LANG[l], "dateModified": upd.isoformat(),
        "about": {"@type": "BarOrPub", "name": "Spički šibice", "address": "Mačvanska 10, Beograd", "url": SITE + "/"},
        "mainEntity": {"@type": "ItemList", "name": t["all_h"], "numberOfItems": n, "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": f'{x["brand"]} {cap(x["name"])}'.strip()}
            for i, x in enumerate([x for b in brands for x in b["items"]])]},
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Spički", "item": SITE + "/" + nb.HOME[l]},
            {"@type": "ListItem", "position": 2, "name": t["crumb"], "item": URL[l]}]
    }, {
        "@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]
    }]
    head = nb.head(l, t["title"], desc, URL[l], URL, up, ld, f"{SITE}/img/og-cover.jpg", "website")
    head = head.replace(f'<link rel="stylesheet" href="{up}consent.css">',
                        f'<link rel="stylesheet" href="{up}consent.css">\n<link rel="stylesheet" href="{up}tabak/tabak.css">')
    out = head + nb.topbar(l, up, hrefs)
    top_html = ""
    if len(top) >= 5:
        top_html = (f'<section class="tb-sec"><h2>{t["top_h"]}</h2><p class="tb-note">{t["top_p"].format(d=d.get("topDays", 90))}</p>'
                    f'<ol class="tb-top">' + "".join(flavor_li(x, l, t, True) for x in top) + "</ol></section>")
    new_html = ""
    if new_items:
        new_html = (f'<section class="tb-sec"><h2>{t["new_h"]}</h2><p class="tb-note">{t["new_p"]}</p>'
                    f'<ul class="tb-list">' + "".join(flavor_li(x, l, t, True) for x in new_items) + "</ul></section>")
    brand_html = "".join(
        f'<section class="tb-brand-sec" data-brand><h3>{e(b["brand"] or "—")} <span class="tb-count">{len(b["items"])}</span></h3>'
        f'<ul class="tb-list">' + "".join(flavor_li(x, l, t) for x in b["items"]) + "</ul></section>" for b in brands)
    faq_html = '<section class="faq"><h2>FAQ</h2>' + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"]) + "</section>"
    out += f"""
<main>
  <article class="wrap narrow tb">
    <p class="crumbs"><a href="{up}{nb.HOME[l]}">Spički</a> / {t['crumb']}</p>
    <h1>{t['h1']}</h1>
    <p class="lead">{t['lead']}</p>
    <p class="tb-stats">{t['stats'].format(n=n, b=len(brands))} · {t['updated']} <time datetime="{upd.isoformat()}">{nb.fmt_date(upd_iso, l)}</time></p>
    {top_html}
    {new_html}
    <section class="tb-sec" id="all">
      <h2>{t['all_h']}</h2>
      <input class="tb-search" type="search" placeholder="{t['search']}" aria-label="{t['search']}" hidden>
      <p class="tb-none" hidden>{t['nothing']}</p>
      <div class="tb-brands">{brand_html}</div>
    </section>
    <section class="tb-sec"><h2>{t['how_h']}</h2><p>{t['how_p']}</p>
      <p><a class="btn btn-fire" href="https://book.spickibg.com/" target="_blank" rel="noopener">{nb.T[l]['book']} ↗</a></p></section>
    <section class="tb-sec"><h2>{t['data_h']}</h2><p>{t['data_p']}</p></section>
    {faq_html}
    {nb.cta(l)}
  </article>
</main>
<script src="{up}tabak/tabak.js" defer></script>
"""
    out += nb.footer(l, up)
    return out


def sitemap(upd_iso):
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    import re
    urls = [u for u in re.findall(r"<url>.*?</url>", sm, re.S) if "/tabak/" not in u]
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{nb.HREFLANG[k]}" href="{URL[k]}"/>' for k in LANGS)
    urls += [f"<url><loc>{URL[l]}</loc><lastmod>{upd_iso}</lastmod>{alt}</url>" for l in LANGS]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n  ' + "\n  ".join(urls) + "\n</urlset>\n")


def main():
    d = load(sys.argv)
    n = check(d)
    upd = datetime.fromisoformat(str(d.get("updatedAt") or datetime.now(timezone.utc).isoformat()).replace("Z", "+00:00")).astimezone(BELGRADE)
    for l in LANGS:
        p = ROOT / SUB[l] / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(d, l, n, upd), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(upd.date().isoformat()), encoding="utf-8")
    print(f"tabak: {n} вкусов, {len(d['brands'])} брендов, топ {len(d.get('top') or [])}, обновлено {upd:%Y-%m-%d %H:%M}")


if __name__ == "__main__":
    main()
