"""Legge cronache/testi/NN.txt e lo trasforma in HTML.

Formato: testo libero. '=== SQUADRA 2-1 SQUADRA' apre una partita, '## TITOLO' una rubrica.
Tabelle, elenchi, barre e quadratini colorati vengono riconosciuti da soli.
"""
import re
from html import escape as e

EMO = re.compile(r"^(?:[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u20E3\u200D▪]|\s(?=[^\w«]))+\s*")
MEDAGLIE = {"🥇": "1", "🥈": "2", "🥉": "3", "🔟": "10"}
PIENE = {"█": 1, "▉": .875, "▊": .75, "▋": .625, "▌": .5, "▍": .375, "▎": .25, "▏": .125, "░": 0}
QUAD = {"🟩": "g", "🟢": "g", "🟥": "r", "🔴": "r", "🟨": "o", "🟧": "a", "🟦": "g", "⬜": "v", "⬛": "n", "❓": "q"}
BARRA = re.compile(r"[█▉▊▋▌▍▎▏░]+")
RIGAQ = re.compile("(?:[%s]\uFE0F?){3,}" % "".join(QUAD))
FP = re.compile(r"^\(?\d+(?:,\d)? ?[-–] ?\d+(?:,\d)?\)?$")


def maiusc(s):
    s = re.sub(r"\bvs\b|[ªº]", "", s)
    return any(c.isalpha() for c in s) and not any(c.islower() for c in s)


def rango(s):
    for k, v in MEDAGLIE.items():
        if s.startswith(k):
            r = s[len(k):].strip()
            return r if r[:2].strip().isdigit() and "\t" in r[:3] else v + " " + r
    m = re.match(r"^(\d)\uFE0F?\u20E3\s*(.*)$", s)
    return f"{m[1]} {m[2]}" if m else None


def netto(s):
    s = s.strip()
    if s[:1] in "✅❌❓📌":
        return s
    return EMO.sub("", rango(s) or s).strip()


def var(s):
    return re.sub(r"⬆\uFE0F?\s*", "▲", re.sub(r"⬇\uFE0F?\s*", "▼", s)).replace("➖", "=").strip()


def tabella(testa, righe):
    n = max(len(r) for r in righe)
    out = "<table>"
    if testa:
        testa = [""] * (n - len(testa)) + testa[-n:]
        out += "<thead><tr>" + "".join(f'<th scope="col">{e(c)}</th>' for c in testa) + "</tr></thead>"
    out += "<tbody>"
    for r in righe:
        k = 1 if re.fullmatch(r"\d+", r[0]) else 0
        out += "<tr>" + "".join(f'<th scope="row">{e(c)}</th>' if i == k else f"<td>{e(c)}</td>" for i, c in enumerate(r + [""] * (n - len(r)))) + "</tr>"
    return f'<div class="tab{" larga" if n > 5 else ""}">{out}</tbody></table></div>'


def numero(s):
    m = re.search(r"-?\d+(?:[.,]\d+)?", s)
    return abs(float(m[0].replace(",", "."))) if m else 0


def scheda_barre(righe):
    """righe: (etichetta, valore, lunghezza)"""
    top = max(r[2] for r in righe) or 1
    return '<dl class="barre">' + "".join(
        f'<div><dt>{e(a)}</dt><dd><span><i style="width:{max(0, l / top * 100):.0f}%"></i></span><b>{e(v)}</b></dd></div>' for a, v, l in righe) + "</dl>"


def scheda_quad(righe):
    out = '<dl class="quadri">'
    for a, segni, v in righe:
        out += f"<div><dt>{e(a)}</dt><dd><span aria-hidden=\"true\">" + "".join(
            f'<i class="{QUAD[c]}"></i>' for c in segni if c in QUAD) + f"</span><b>{e(v)}</b></dd></div>"
    return out + "</dl>"


def cella(r):
    """'1  Real Qaeda   18  5 3 0' -> ['1','Real Qaeda','18','5','3','0']"""
    t = r.split()
    out = [t.pop(0)] if t and t[0].isdigit() and len(t) > 1 and not re.match(r"^[-+\d]", t[1]) else []
    nome = []
    while t and not re.match(r"^[-+]?\d", t[0]):
        nome.append(t.pop(0))
    return out + [" ".join(nome)] + t


def blocchi(gruppi):
    """Lista di (tipo, contenuto)."""
    out, testa = [], None
    i = 0
    while i < len(gruppi):
        g = [x.replace("➡\uFE0F", "→").replace("➡", "→") for x in gruppi[i]]
        if len(g) == 2 and re.match(r"^⚽+ \d+$", g[1]):
            g[1] = g[1].replace("⚽", "█")
        i += 1
        tutto = "\n".join(g)
        # tabella con tabulazioni
        if "\t" in g[0]:
            r = [[netto(c) for c in x.split("\t")] for x in g]
            out.append(("html", tabella(r[0], r[1:])))
            continue
        # tabella a spazi con riga di trattini
        if any(re.fullmatch(r"\s*-{6,}", x) for x in g):
            r = [x for x in g if not re.fullmatch(r"\s*-{6,}", x)]
            testata = []
            if not re.search(r"\s\d", r[0]) or re.match(r"^(SQUADRA|POS)", r[0].strip()):
                testata = re.split(r"\s+", r.pop(0).strip())
            out.append(("html", tabella(testata, [cella(x) for x in r])))
            continue
        # intestazione staccata
        if len(g) == 1 and g[0].count("|") >= 2:
            testa = [x.strip() for x in g[0].split("|")]
            continue
        # righe 'Squadra • 21 | -7'
        if len(g) > 2 and all(re.search(r" [•|] ", x) and not x.strip().startswith("•") for x in g):
            r = []
            for x in g:
                k = rango(x.strip())
                x = EMO.sub("", k or x.strip())
                m = re.match(r"^(\d+) (?=\D)(.*)$", x) if k else None
                c = [y.strip() for y in re.split(r" [•|] ", m[2] if m else x)]
                if len(c) == 2 and re.search(r"[➖⬆⬇]", c[1]):
                    c = [c[0]] + c[1].split(" ", 1)
                r.append(([m[1]] if m else []) + [var(y) for y in c])
            out.append(("html", tabella(testa, r)))
            testa = None
            continue
        # 'Nome  +7 🟢 ███'
        m = [re.match(r"^(.+?)\s+([-+]?\d+) (🟢|🔴|⚪)\s*(█*)$", x.strip()) for x in g]
        if len(g) > 2 and all(m):
            out.append(("html", scheda_barre([(x[1], x[2], len(x[4])) for x in m]).replace('"barre"', '"barre segno"')
                        .replace("<b>-", '<b class="giu">-')))
            continue
        # 'Nome      78,88' incolonnato, senza intestazione
        if len(g) > 3 and all(re.match(r"^\s*\S.*?\s+\d+(,\d+)?$", x) for x in g) and any(re.search(r"\S\s{2,}\d", x) for x in g):
            out.append(("html", tabella(None, [cella(x) for x in g])))
            continue
        # barre
        if BARRA.search(tutto) and (BARRA.match(g[-1].strip()) or all(BARRA.search(x) for x in g)):
            r = []
            if len(g) == 2 and BARRA.match(g[1].strip()):
                r = [(netto(g[0]), g[1].strip())]
            else:
                for x in g:
                    m = BARRA.search(x)
                    r.append((netto(x[:m.start()]), x[m.start():].strip()))
            r = [(re.sub(r"^\d+ (?=\D)", "", a) if False else a, BARRA.sub("", b).strip(), sum(PIENE[c] for c in BARRA.match(b)[0])) for a, b in r]
            r = [(a, v, numero(v) if v else l) for a, v, l in r]
            if out and out[-1][0] == "barre":
                out[-1][1].extend(r)
            else:
                out.append(("barre", r))
            continue
        # legenda a quadratini
        if len(g) > 1 and all(re.match("^[%s] [A-ZÀ-Ý]" % "".join(QUAD), x.strip()) for x in g):
            out.append(("html", '<ul class="legenda-q">' + "".join(f'<li><i class="{QUAD[x.strip()[0]]}"></i>{e(x.strip()[2:])}</li>' for x in g) + "</ul>"))
            continue
        # quadratini
        if len(g) == 2 and RIGAQ.match(g[1].strip()) or (len(g) == 2 and re.match("^[🟩🟥⬜]", g[1].strip()) and not maiusc(g[1]) and re.fullmatch(r"[🟩🟥⬜]+ [-+]?\d+", g[1].strip())):
            m = re.match("((?:[%s]\uFE0F?)+)\\s*(.*)$" % "".join(QUAD), g[1].strip())
            r = (netto(g[0]), m[1], m[2])
            if out and out[-1][0] == "quad":
                out[-1][1].append(r)
            else:
                out.append(("quad", [r]))
            continue
        # elenchi
        if len(g) == 1 and g[0].startswith('📌') and len(g[0]) < 40 and not g[0].rstrip().endswith('.'):
            out.append(("h4", g[0][1:].strip()))
            continue
        if all(re.match(r"^\s*(?:[•*]|\d+\.|✅|❌|❓|📌|[-–] )\s*", x) for x in g):
            voci = ""
            for x in g:
                x = x.strip()
                segno = {"✅": "✓ ", "❌": "✗ ", "❓": "? "}.get(x[0], "")
                num = re.match(r"^(\d+)\.\s", x)
                x = re.sub(r"^(?:[•*✅❌❓📌]\uFE0F?|\d+\.|[-–])\s*", "", x)
                voci += f"<li{' class=\"segno\"' if num or segno else ''}>{(num[1] + '. ') if num else segno}{e(x)}</li>"
            out.append(("html", f'<ul class="elenco">{voci}</ul>'))
            continue
        r = [x.strip() for x in g]
        n = [netto(x) for x in r]
        # movimenti con frecce iniziali
        if len(g) > 3 and all(re.match("^[➖🔺🔻]", x) for x in r):
            out.append(("html", '<ul class="righe">' + "".join(f'<li>{ {"➖": "=", "🔺": "▲", "🔻": "▼"}[x[0]] } {e(y)}</li>' for x, y in zip(r, n)) + "</ul>"))
            continue
        n = [re.sub(r"\s*🔥+$", "", x) for x in n]
        if len(n) == 2 and maiusc(n[0]) and re.match(r"^\(\d+ PT", n[1]):
            out += [("h3", n[0]), ("html", f"<p>{e(n[1])}</p>")]
            continue
        if len(n) > 1 and all(maiusc(x) for x in n):
            out.append(("html", '<ul class="strilli">' + "".join(f"<li>{e(x)}</li>" for x in n) + "</ul>"))
            continue
        # titoletto, con eventuale seguito sulle righe sotto
        if maiusc(n[0]) and len(re.sub(r"[^A-ZÀ-Ý]", "", n[0])) > 1 and not n[0].startswith("("):
            out.append(("h3", EMO.sub("", r[0]) if r[0][:1] in MEDAGLIE else n[0]))
            r, n = r[1:], n[1:]
            if not n:
                continue
        elif re.match(r"^(Dichiarazioni immaginarie|I protagonisti|I numeri della giornata|Movimenti in classifica|Oligarchia attuale|Regime ideale)", n[0]):
            out.append(("h4", n[0].rstrip(":")))
            r, n = r[1:], n[1:]
            if not n:
                continue
        if len(n) == 1 and re.fullmatch(r"[🍑💀\s]+", r[0]):
            out.append(("html", f'<p class="metro" aria-label="{len(r[0])} su 5">{r[0]}</p>'))
        elif len(n) > 1:
            righe = "".join(f"<li>{e(y or x)}</li>" for x, y in zip(r, n))
            out.append(("html", f'<ul class="righe">{righe}</ul>'))
        else:
            out.append(("html", f"<p>{e(n[0])}</p>"))
    return out


def html(gruppi, voci=False, due=False):
    pezzi = []
    for t, c in blocchi(gruppi):
        if t == "h3":
            pezzi.append(("h3", f"<h3>{e(c)}</h3>"))
        elif t == "h4":
            pezzi.append(("", f"<h4>{e(c)}</h4>"))
        else:
            pezzi.append(("", scheda_barre(c) if t == "barre" else scheda_quad(c) if t == "quad" else c))
    if not voci:
        return "".join(x for _, x in pezzi)
    out, aperta, n = "", False, sum(t == "h3" for t, _ in pezzi)
    prec = ""
    for t, x in pezzi:
        nuovo, prec = t == "h3" and prec != "h3", t
        if nuovo:
            out += ("</div>" if aperta else "") + '<div class="voce">'
            aperta = True
        out += x
    return f'<div class="voci{" due" if due and n > 3 else ""}">{out}{"</div>" if aperta else ""}</div>'


def leggi(testo):
    """-> apertura (gruppi), partite [(riga, gruppi)], rubriche [(titolo, gruppi)]"""
    ap, partite, rubriche = [], [], []
    dest = ap
    for g in re.split(r"\n\s*\n", testo.strip("\n")):
        g = [x for x in g.split("\n") if x.strip()]
        if not g:
            continue
        if g[0].startswith("=== "):
            partite.append((g[0][4:], []))
            dest = partite[-1][1]
            g = g[1:]
        elif g[0].startswith("## "):
            rubriche.append((g[0][3:], []))
            dest = rubriche[-1][1]
            g = g[1:]
        if g and not (len(g) == 1 and FP.match(g[0].strip()) and partite and dest is partite[-1][1] and not dest):
            dest.append(g)
    return ap, partite, rubriche
