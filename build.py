#!/usr/bin/env python3
"""Genera il sito della Gazzetta del Fantabebeto.

Ogni cartella che contiene un numero.json è un numero del giornale.
Uso: python3 build.py   (serve Pillow solo per creare le immagini leggere)
"""
import json, re
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://kradeee.github.io/gazzetta-fantabebeto/"
NOME = "La Gazzetta del Fantabebeto"


def pulito(s):
    return re.sub(r"\s+", " ", s).strip()


def immagini(cart, n):
    """Crea versioni WebP leggere, solo se mancano."""
    out = cart / "img"
    out.mkdir(exist_ok=True)
    lavori = [(cart / f"vignette/{n:02}.jpg", out / f"{n:02}.webp", 748, 80),
              (cart / f"vignette/{n:02}.jpg", out / f"{n:02}-s.webp", 320, 76),
              (cart / f"pagine/{n:02}.jpg", out / f"tavola-{n:02}.webp", 1500, 80)]
    for src, dst, w, q in lavori:
        if src.exists() and not dst.exists():
            from PIL import Image
            im = Image.open(src).convert("RGB")
            if im.width > w:
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            im.save(dst, quality=q, method=6)


class Numero:
    def __init__(self, cart):
        self.cart, self.id = cart, cart.name
        self.info = json.loads((cart / "numero.json").read_text("utf-8"))
        self.pag = json.loads((cart / "contenuti.json").read_text("utf-8"))
        for p in self.pag:
            n = p["pagina"]
            p["x"] = self.info["pagine"][str(n)]
            parti = [pulito(s) for s in p["sezione"].split("/")]
            p["nome"], p["chi"] = parti[0], parti[1] if len(parti) > 1 else ""
            p["colore"] = "rosso" if n % 2 else "verde"
            p["sq"] = "partite" in p
            immagini(cart, n)
        self.squadre = [p for p in self.pag if p["sq"]]
        self.per_nome = {p["nome"]: p for p in self.squadre}
        self.nome = f'{self.info["titolo"]} {self.info["anno"]}'

    def link(self, p, base):
        """base = percorso relativo fino alla cartella del numero."""
        return base + (p["x"]["slug"] + "/" if p["x"]["slug"] else "") or "./"


def pagina(titolo, descr, corpo, su, percorso, img, barra="", classe=""):
    """su = percorso relativo fino alla radice del sito."""
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titolo)}</title>
<meta name="description" content="{e(descr)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#ffe8da">
<meta property="og:type" content="article">
<meta property="og:locale" content="it_IT">
<meta property="og:site_name" content="{NOME}">
<meta property="og:title" content="{e(titolo)}">
<meta property="og:description" content="{e(descr)}">
<meta property="og:url" content="{URL}{percorso}">
<meta property="og:image" content="{URL}{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{su}assets/icona.svg" type="image/svg+xml">
<link rel="preload" href="{su}assets/fonts/barlow-condensed-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{su}assets/stile.css">
</head>
<body class="{classe}">
<a class="salta" href="#contenuto">Vai al contenuto</a>
<div class="foglio">
{corpo}
</div>
{barra}
<script src="{su}assets/gazzetta.js" defer></script>
</body>
</html>
"""


def testata_num(N, n=None):
    i = N.info
    coda = f" / {n:02}" if n else ""
    return (f'<div class="riga-alta"><span class="acc">{e(i["titolo"])} / {e(i["anno"])}</span>'
            f'<span>{e(i["stagione"])}{coda}</span></div>')


def foto(N, p, base, subito=True):
    n = p["pagina"]
    car = 'fetchpriority="high"' if subito else 'loading="lazy"'
    return (f'<img class="vignetta" src="{base}img/{n:02}.webp" width="748" height="492" '
            f'alt="{e(p["x"]["alt"])}" {car}>')


def pannello(N, p, base):
    if p["sq"]:
        voci = ""
        for k, v in p["dati"].items():
            if k.startswith("Cammino"):
                continue
            v = e(pulito(v))
            if k == "Prossima sfida":
                v = f'<a href="{N.link(N.per_nome[p["dati"][k]], base)}">{v}</a>'
            voci += f'<div><dt>{e(k)}</dt><dd>{v}</dd></div>'
        return f'<dl class="pannello numeri">{voci}</dl>'
    righe = ""
    for r in p["dati"]:
        r = pulito(r)
        if r == p["x"]["pannello"]:
            continue
        t = e(r)
        m = re.match(r"^(\d\d)(–\d\d)? / (.*)$", r)
        if p["pagina"] == 1 and m:
            q = "#squadre" if m[2] else N.link(N.pag[int(m[1]) - 1], base)
            t = f'<a href="{q}"><b>{m[1]}{m[2] or ""}</b> {e(m[3])}</a>'
        righe += f"<li>{t}</li>"
    return f'<div class="pannello lista"><h2>{e(p["x"]["pannello"])}</h2><ul>{righe}</ul></div>'


def cammino(N, p, base):
    esiti = {"V": "vittoria", "P": "pareggio", "S": "sconfitta"}
    celle = ""
    for m in p["partite"]:
        a = m["avversario"]
        sig = N.per_nome[a]["sigla"]
        celle += (f'<li class="{m["esito"]}"><a href="{N.link(N.per_nome[a], base)}" '
                  f'aria-label="{m["giornata"]}ª giornata, {e(a)}, {m["gol_fatti"]} a {m["gol_subiti"]}, {esiti[m["esito"]]}">'
                  f'<small>{m["giornata"]}ª {sig}</small>{m["gol_fatti"]}–{m["gol_subiti"]}</a></li>')
    pros = N.per_nome[p["dati"]["Prossima sfida"]]
    celle += (f'<li class="next"><a href="{N.link(pros, base)}" aria-label="Prossima sfida, {e(pros["nome"])}">'
              f'<small>{N.info["giornata_successiva"]}</small>{pros["sigla"]}</a></li>')
    g = p["partite"]
    return (f'<ol class="cammino">{celle}</ol><p class="legenda"><span>Dalla {g[0]["giornata"]}ª alla {g[-1]["giornata"]}ª / '
            f'Il primo punteggio è della squadra in pagina</span><span>{len(g)} partite</span></p>')


def testo(p):
    a = p["articolo"]
    occ = "" if p["sq"] else f'<h2 class="occhiello">{e(p["x"]["occhiello"])}</h2>'
    return (f'{occ}<div class="articolo"><p class="attacco">{e(a[0])}</p><div class="colonne">'
            + "".join(f"<p>{e(x)}</p>" for x in a[1:]) + "</div></div>"
            f'<aside class="chiusura"><h2>{e(p["x"]["chiusura"])}</h2><p>{e(p["chiusura"])}</p></aside>')


def riga_indice(N, p, base):
    n = p["pagina"]
    chi = f'{p["posizione"]}º {p["nome"]}' if p["sq"] else p["nome"]
    return (f'<li class="{p["colore"]}"><a href="{N.link(p, base)}"><img src="{base}img/{n:02}-s.webp" width="320" height="210" alt="" loading="lazy">'
            f'<span class="t"><small>{e(chi)}</small><strong>{e(p["titolo"])}</strong></span><span class="n">{n:02}</span></a></li>')


def num(s):
    return float(s.replace(",", "."))


def classifiche(N, base):
    r1 = r2 = ""
    for p in N.squadre:
        d = p["dati"]
        r1 += (f'<tr><td>{p["posizione"]}</td><th scope="row"><a href="{N.link(p, base)}">{e(p["nome"])}</a></th>'
               + "".join(f"<td>{x.strip()}</td>" for x in d["Vinte • Pari • Perse"].split("·"))
               + f'<td class="gol">{"–".join(x.strip() for x in d["Gol fatti • Subiti"].split("·"))}</td><td class="pt">{d["Punti"]}</td></tr>')
    for k, p in enumerate(sorted(N.squadre, key=lambda p: -num(p["dati"]["Fantapunti"])), 1):
        r2 += (f'<tr><td>{k}</td><th scope="row"><a href="{N.link(p, base)}">{e(p["nome"])}</a></th>'
               f'<td class="pt">{p["dati"]["Fantapunti"]}</td></tr>')
    return f"""<section class="classifiche" id="classifica">
<div><h2>La classifica</h2><table><thead><tr><th scope="col"><abbr title="Posizione">#</abbr></th><th scope="col">Squadra</th><th scope="col"><abbr title="Vinte">V</abbr></th><th scope="col"><abbr title="Pareggiate">P</abbr></th><th scope="col"><abbr title="Perse">S</abbr></th><th scope="col">Gol</th><th scope="col"><abbr title="Punti">Pt</abbr></th></tr></thead><tbody>{r1}</tbody></table></div>
<div><h2>I fantapunti</h2><table><thead><tr><th scope="col"><abbr title="Posizione">#</abbr></th><th scope="col">Squadra</th><th scope="col">Totale</th></tr></thead><tbody>{r2}</tbody></table></div>
</section>
<p class="legenda"><span>{e(N.info["giornata"])}</span><span>{e(N.info["incontri"])}</span></p>"""


def piede(N, base):
    mb = (N.cart / N.info["pdf"]).stat().st_size / 1e6
    return (f'<footer><p class="nome">{NOME}</p><p class="satira">Vignette e cronache politiche sono satira. I risultati, purtroppo per qualcuno, no.</p>'
            f'<p class="link"><a href="{base}tavole/">Sfoglia le tavole originali</a>'
            f'<a href="{base}{e(N.info["pdf"])}" download>Scarica il PDF ({mb:.0f} MB)</a></p></footer>')


def copertina(N, base, su, percorso, archivio=""):
    p = N.pag[0]
    altre = [q for q in N.pag[1:] if not q["sq"]]
    corpo = f"""<header>{testata_num(N)}
<p class="testata"><a href="{su or './'}">{NOME}</a></p>
<p class="striscia">{"".join(f"<span>{e(s)}</span>" for s in N.info["striscia"])}</p></header>
<main id="contenuto" class="rosso">
<h1 class="apertura">{e(p["titolo"])}</h1>
<p class="sommario forte">{e(p["sottotitolo"])}</p>
<div class="scena">{foto(N, p, base)}{pannello(N, p, base)}</div>
{testo(p)}
{classifiche(N, base)}
<section id="squadre"><h2 class="titolo-sez">Le dieci squadre</h2><ol class="indice">{"".join(riga_indice(N, q, base) for q in N.squadre)}</ol></section>
<section id="fuori-campo"><h2 class="titolo-sez">Fuori campo</h2><ol class="indice">{"".join(riga_indice(N, q, base) for q in altre)}</ol></section>
{archivio}</main>{piede(N, base)}"""
    return pagina(f'{p["titolo"]} | {NOME}', p["sottotitolo"], corpo, su, percorso, f"{N.id}/vignette/01.jpg", classe="copertina")


def articolo(N, k):
    p, base, su = N.pag[k], "../", "../../"
    n = p["pagina"]
    prec, succ = N.pag[k - 1], N.pag[(k + 1) % len(N.pag)]
    pos = f'{p["posizione"]}º in lega' if p["sq"] else "Fuori campo"
    chi = f' <i>/</i> {e(p["chi"])}' if p["chi"] else ""
    corpo = f"""<header>{testata_num(N, n)}
<p class="testata piccola"><a href="{su}">{NOME}</a></p></header>
<main id="contenuto" class="{p["colore"]}">
<p class="sopra"><span class="acc">{e(p["nome"])}{chi}</span><span>{pos}</span></p>
<h1>{e(p["titolo"])}</h1>
<p class="sommario">{e(p["sottotitolo"])}</p>
<div class="scena">{foto(N, p, base)}{pannello(N, p, base)}</div>
{cammino(N, p, base) if p["sq"] else ""}
{testo(p)}
<p class="azioni"><button type="button" data-condividi hidden>Condividi nel gruppo</button><a href="{base}tavole/#p{n:02}">Vedi la tavola originale</a></p>
</main>{piede(N, base)}"""
    barra = f"""<nav class="barra" aria-label="Pagine"><a rel="prev" href="{N.link(prec, base)}" aria-label="Pagina precedente, {e(prec["titolo"])}"><b aria-hidden="true">←</b><span>{e(prec["titolo"])}</span></a>
<a class="idx" href="{base}#squadre" aria-label="Indice, pagina {n} di {len(N.pag)}">Indice <small>{n:02}/{len(N.pag)}</small></a>
<a rel="next" href="{N.link(succ, base)}" aria-label="Pagina successiva, {e(succ["titolo"])}"><span>{e(succ["titolo"])}</span><b aria-hidden="true">→</b></a></nav>"""
    di = f' ({p["nome"]})' if p["sq"] else ""
    return pagina(f'{p["titolo"]}{di} | {NOME}', p["sottotitolo"], corpo, su,
                  f'{N.id}/{p["x"]["slug"]}/', f"{N.id}/vignette/{n:02}.jpg", barra)


def tavole(N):
    base, su = "../", "../../"
    fogli = "".join(
        f'<figure id="p{p["pagina"]:02}"><a href="{base}pagine/{p["pagina"]:02}.jpg" aria-label="Apri la pagina {p["pagina"]} a piena risoluzione">'
        f'<img src="{base}img/tavola-{p["pagina"]:02}.webp" width="1500" height="2050" alt="Pagina {p["pagina"]}, {e(p["titolo"])}" loading="lazy"></a>'
        f'<figcaption><span>{p["pagina"]:02} di {len(N.pag)}</span><a href="{N.link(p, base)}">Leggi il testo</a></figcaption></figure>'
        for p in N.pag)
    corpo = f"""<header>{testata_num(N)}<p class="testata piccola"><a href="{su}">{NOME}</a></p></header>
<main id="contenuto" class="rosso"><h1>Le tavole originali</h1>
<p class="sommario">Il giornale com’è stato impaginato. Tocca una pagina per aprirla a piena risoluzione.</p>
<div class="tavole">{fogli}</div></main>{piede(N, base)}"""
    barra = f'<nav class="barra sola" aria-label="Pagine"><a class="idx" href="{base}">Torna al numero</a></nav>'
    return pagina(f"Le tavole originali, {N.nome} | {NOME}", f"{N.nome}, tutte le {len(N.pag)} pagine.", corpo, su,
                  f"{N.id}/tavole/", f"{N.id}/vignette/01.jpg", barra, "larga")


def scrivi(path, html):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, "utf-8")


def main():
    numeri = sorted((Numero(f.parent) for f in ROOT.glob("*/numero.json")), key=lambda N: N.info["data"], reverse=True)
    for N in numeri:
        for p in N.squadre:
            p["sigla"] = re.sub(r"^F\.C\. ", "", p["nome"])[:3].upper()
        scrivi(N.cart / "index.html", copertina(N, "", "../", f"{N.id}/"))
        for k in range(1, len(N.pag)):
            scrivi(N.cart / N.pag[k]["x"]["slug"] / "index.html", articolo(N, k))
        scrivi(N.cart / "tavole/index.html", tavole(N))
    archivio = ""
    if len(numeri) > 1:
        voci = "".join(f'<li class="rosso"><a href="{N.id}/"><img src="{N.id}/img/01-s.webp" width="320" height="210" alt="" loading="lazy">'
                       f'<span class="t"><small>{e(N.nome)}</small><strong>{e(N.pag[0]["titolo"])}</strong></span></a></li>' for N in numeri[1:])
        archivio = f'<section id="edicola"><h2 class="titolo-sez">I numeri precedenti</h2><ol class="indice">{voci}</ol></section>'
    N = numeri[0]
    scrivi(ROOT / "index.html", copertina(N, f"{N.id}/", "", "", archivio))
    print("Numeri generati:", ", ".join(N.id for N in numeri))


if __name__ == "__main__":
    main()
