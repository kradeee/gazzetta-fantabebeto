"""Genera le cronache di ogni giornata da cronache/cronache.json. Lo richiama redazione.py.

Per una vignetta dedicata metti cronache/vignette/NN.jpg (NN = giornata):
prende il posto di quella dello speciale indicata nel JSON.
"""
import json
from html import escape as e
import build as b

DIR = b.ROOT / "cronache"


def leggi():
    f = DIR / "cronache.json"
    return sorted(json.loads(f.read_text("utf-8")), key=lambda d: d["giornata"]) if f.exists() else []


def virgola(x):
    return str(x).replace(".", ",")


def capoversi(t):
    return "".join(f"<p>{e(r)}</p>" for r in t.split("\n") if r.strip())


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
    for k, d in enumerate(dati):
        g, img = d["giornata"], immagine(d, speciale)
        partite = ""
        for m in d["partite"]:
            (x, y), sq = m["gol"], m["squadre"]
            for t, v in ((sq[0], x - y), (sq[1], y - x)):
                punti[t] = punti.get(t, 0) + (3 if v > 0 else v == 0)
            righe = "".join(
                f'<p><a href="../../{schede.link(schede.per_nome[t], schede.id + "/")}">{e(t)}</a>'
                + (f'<small>{virgola(m["fp"][i])}</small>' if m["fp"] else "") + f'<b>{m["gol"][i]}</b></p>'
                for i, t in enumerate(sq))
            partite += (f'<section class="partita"><div class="tabellino">{righe}</div>'
                        f'<div><h2>{e(m["titolo"])}</h2>{capoversi(m["testo"])}</div></section>')
        # A fine periodo vale l'ordine ufficiale delle schede, prima quello alfabetico
        ultima = max(x["giornata"] for x in schede.squadre[0]["partite"])
        uff = {p["nome"]: p["posizione"] for p in schede.squadre} if g == ultima else {}
        ordine = sorted(punti, key=lambda t: (-punti[t], uff.get(t, 0), t.lower()))
        righe = "".join(f'<tr><th scope="row">{e(t)}</th><td class="pt">{punti[t]}</td></tr>' for t in ordine)
        nota_cl = "" if uff else '<p class="nota">A pari punti, ordine alfabetico.</p>'
        nota = f'<p class="nota">{e(d["nota"])}</p>' if d["nota"] else ""
        corpo = f"""<header>{testa}<p class="testata piccola"><a href="../../">{b.NOME}</a></p></header>
<main id="contenuto" class="rosso">
<p class="sopra"><span class="acc">{g}ª giornata</span><span>Numero {g - 5}</span></p>
<h1>{e(d["titolo"])}</h1><p class="sommario">{e(d["apertura"])}</p>
<img class="vignetta apre" src="../../{img[0]}" width="748" height="492" alt="{e(img[3])}" fetchpriority="high">
{nota}{partite}
<div class="fine"><aside class="chiusura"><h2>Fuori campo</h2><p class="titoletto">{e(d["rubrica"])}</p><div>{capoversi(d["chiusura"])}</div></aside>
<section><h2 class="occhiello">La classifica dopo la {g}ª</h2><table><tbody>{righe}</tbody></table>{nota_cl}</section></div>
<p class="azioni"><button type="button" data-condividi hidden>Condividi nel gruppo</button></p>
</main>{piede}"""

        def lato(j, rel, freccia):
            if not 0 <= j < len(dati):
                return "<span></span>"
            t = f'{dati[j]["giornata"]}ª giornata'
            a = f'<b aria-hidden="true">{freccia}</b>'
            return f'<a rel="{rel}" href="../{dati[j]["giornata"]:02}/">' + (f"{a}{t}" if rel == "prev" else f"{t}{a}") + "</a>"
        barra = (f'<nav class="barra" aria-label="Giornate">{lato(k - 1, "prev", "←")}<a class="idx" href="../">Cronache</a>{lato(k + 1, "next", "→")}</nav>')
        b.scrivi(DIR / f"{g:02}/index.html", b.pagina(f'{d["titolo"]} ({g}ª giornata) | {b.NOME}', d["apertura"], corpo,
                                                      "../../", f"cronache/{g:02}/", img[2], barra))
    print("Cronache generate:", len(dati))
