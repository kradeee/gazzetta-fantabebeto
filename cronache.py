"""Genera le cronache di ogni giornata da cronache/cronache.json. Lo richiama redazione.py.

Per una vignetta dedicata metti cronache/vignette/NN.jpg (NN = giornata):
prende il posto di quella dello speciale indicata nel JSON.
"""
import json
import re
from html import escape as e
import build as b
import testi

DIR = b.ROOT / "cronache"


def leggi():
    f = DIR / "cronache.json"
    return sorted(json.loads(f.read_text("utf-8")), key=lambda d: d["giornata"]) if f.exists() else []


def virgola(x):
    return str(x).replace(".", ",")


def immagine(d, speciale):
    """(webp grande, webp piccola, jpg per le anteprime, testo alternativo), dalla radice."""
    g = d["giornata"]
    src = DIR / f"vignette/{g:02}.jpg"
    if src.exists():
        (DIR / "img").mkdir(exist_ok=True)
        for suff, w in (("", 748), ("-s", 320)):
            out = DIR / f"img/{g:02}{suff}.webp"
            if not out.exists():
                from PIL import Image
                im = Image.open(src).convert("RGB")
                im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(out, quality=80, method=6)
        return f"cronache/img/{g:02}.webp", f"cronache/img/{g:02}-s.webp", f"cronache/vignette/{g:02}.jpg", d.get("alt", "")
    n = int(d["immagine"].split("/")[-1][:2])
    s = speciale.id
    return f"{s}/img/{n:02}.webp", f"{s}/img/{n:02}-s.webp", f"{s}/vignette/{n:02}.jpg", speciale.info["pagine"][str(n)]["alt"]


def genera(numeri):
    dati = leggi()
    if not dati:
        return
    speciale = next(N for N in numeri if N.id == "natale-2026")
    schede = numeri[0]
    testa = (f'<div class="riga-alta"><span class="acc">Le cronache</span><span>{e(schede.info["stagione"])}</span></div>')
    piede = f'<footer><p class="nome">{b.NOME}</p><p class="satira">Cronache satiriche. I risultati, purtroppo per qualcuno, no.</p></footer>'

    # Indice, dalla più recente
    voci = ""
    for d in reversed(dati):
        voci += (f'<li class="rosso"><a href="{d["giornata"]:02}/"><img src="../{immagine(d, speciale)[1]}" width="320" height="210" alt="" loading="lazy">'
                 f'<span class="t"><small>{d["giornata"]}ª giornata</small><strong>{e(d["titolo"])}</strong></span></a></li>')
    descr = "Si parte dai 59 di Riccardo e si finisce con sei gol nel sonno. In mezzo, 55 partite e due classifiche a seconda di chi prende la parola."
    corpo = f"""<header>{testa}<p class="testata piccola"><a href="../">{b.NOME}</a></p></header>
<main id="contenuto" class="rosso"><h1>Undici domeniche di processo</h1><p class="sommario">{descr}</p>
<ol class="indice cronache">{voci}</ol></main>{piede}"""
    barra = '<nav class="barra sola" aria-label="Pagine"><a class="idx" href="../">Torna alla prima pagina</a></nav>'
    b.scrivi(DIR / "index.html", b.pagina(f"Le cronache | {b.NOME}", descr, corpo, "../", "cronache/",
                                          "cronache/vignette/copertina.jpg" if (DIR / "vignette/copertina.jpg").exists() else immagine(dati[-1], speciale)[2], barra))

    punti = {}
    chiave = lambda t: re.sub(r"[^A-Z0-9]", "", t.upper())
    for k, d in enumerate(dati):
        g, img = d["giornata"], immagine(d, speciale)
        apertura, partite_t, rubriche = testi.leggi((DIR / f"testi/{g:02}.txt").read_text("utf-8"))
        ufficiali = {frozenset(m["squadre"]): m for m in d["partite"]}
        nomi = {chiave(t): t for m in d["partite"] for t in m["squadre"]}
        for m in d["partite"]:
            (x, y), sq = m["gol"], m["squadre"]
            for t, v in ((sq[0], x - y), (sq[1], y - x)):
                punti[t] = punti.get(t, 0) + (3 if v > 0 else v == 0)
        partite = ""
        for riga, gruppi in partite_t:
            r = re.match(r"^(.+?) (\d+)[-–](\d+) (.+?)(?: \(.*\))?$", riga)
            sq = nomi[chiave(r[1])], nomi[chiave(r[4])]
            m = ufficiali[frozenset(sq)]
            val = {t: (m["gol"][i], m["fp"][i] if m["fp"] else None) for i, t in enumerate(m["squadre"])}
            if [val[sq[0]][0], val[sq[1]][0]] != [int(r[2]), int(r[3])]:
                print(f"  attenzione, {g}ª: nel testo {riga}, nei dati {val}")
            righe = "".join(
                f'<p><a href="../../{schede.link(schede.per_nome[t], schede.id + "/")}">{e(t)}</a>'
                + (f"<small>{virgola(val[t][1])}</small>" if val[t][1] is not None else "") + f"<b>{val[t][0]}</b></p>" for t in sq)
            # la prima riga breve è il titolo del pezzo
            tit = ""
            if len(gruppi[0]) == 1 and (testi.maiusc(gruppi[0][0]) or g in (9, 10)):
                tit, gruppi = f"<h2>{e(testi.netto(gruppi[0][0]))}</h2>", gruppi[1:]
            partite += f'<section class="partita"><div class="tabellino">{righe}</div><div class="testo">{tit}{testi.html(gruppi)}</div></section>'

        blocchi_r, indice = "", ""
        for n, (t, gruppi) in enumerate(rubriche, 1):
            blocchi_r += f'<section class="partita rubrica" id="r{n}"><h2>{e(t)}</h2><div class="testo">{testi.html(gruppi, True, bool(re.search("CULOMETRO|BORSA|PREMI", t)))}</div></section>'
            indice += f'<li><a href="#r{n}">{e(t)}</a></li>'
        if d["classifica"]:
            ordine = sorted(punti, key=lambda t: (-punti[t], t.lower()))
            righe = "".join(f'<tr><th scope="row">{e(t)}</th><td>{punti[t]}</td></tr>' for t in ordine)
            blocchi_r += (f'<section class="partita rubrica" id="classifica"><h2>La classifica dopo la {g}ª</h2><div class="testo"><div class="tab"><table><tbody>{righe}</tbody></table></div>'
                          '<p class="nota">A pari punti, ordine alfabetico.</p></div></section>')
        sommario = apertura[0][0]
        if g == 13:
            sommario = apertura[1][0]
            apertura = [apertura[1], apertura[0]] + apertura[2:]
        intro = testi.html(apertura[1:])
        nota = f'<p class="nota">{e(d["nota"])}</p>' if d["nota"] else ""
        d["sommario"] = sommario
        lungo = ' class="lungo"' if len(d["titolo"]) > 40 else ""
        menu = f'<nav class="sommarietto" aria-label="In questo numero"><h2>In questo numero</h2><ul><li><a href="#partite">Le cinque partite</a></li>{indice}</ul></nav>' if len(rubriche) > 3 else ""
        corpo = f"""<header>{testa}<p class="testata piccola"><a href="../../">{b.NOME}</a></p></header>
<main id="contenuto" class="rosso">
<p class="sopra"><span class="acc">{g}ª giornata</span><span>Numero {g - 5}</span></p>
<h1{lungo}>{e(d["titolo"])}</h1><p class="sommario">{e(sommario)}</p>
<img class="vignetta apre" src="../../{img[0]}" width="748" height="492" alt="{e(img[3])}" fetchpriority="high">
{nota}{f'<div class="intro">{intro}</div>' if intro else ""}{menu}
<div id="partite">{partite}</div>{blocchi_r}
<p class="azioni"><button type="button" data-condividi hidden>Condividi nel gruppo</button></p>
</main>{piede}"""

        def lato(j, rel, freccia):
            if not 0 <= j < len(dati):
                return "<span></span>"
            t = f'{dati[j]["giornata"]}ª giornata'
            a = f'<b aria-hidden="true">{freccia}</b>'
            return f'<a rel="{rel}" href="../{dati[j]["giornata"]:02}/">' + (f"{a}{t}" if rel == "prev" else f"{t}{a}") + "</a>"
        barra = (f'<nav class="barra" aria-label="Giornate">{lato(k - 1, "prev", "←")}<a class="idx" href="../">Cronache</a>{lato(k + 1, "next", "→")}</nav>')
        b.scrivi(DIR / f"{g:02}/index.html", b.pagina(f'{d["titolo"]} ({g}ª giornata) | {b.NOME}', sommario, corpo,
                                                      "../../", f"cronache/{g:02}/", img[2], barra))
    print("Cronache generate:", len(dati))
