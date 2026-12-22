"""Eseguire al posto di build.py per rigenerare anche il portale."""
import build as b
import cronache
from html import escape as esc

def front(issues):
    n=issues[0]
    teams=sorted(n.squadre,key=lambda t:t['posizione'])
    stories=[p for p in n.pag[1:] if not p['sq']]
    info=n.info
    cover=n.pag[0]
    link=lambda p:esc(n.link(p,n.id+'/'))
    def img(p,small=True):
        return f'<img src="{n.id}/img/{p["pagina"]:02}{"-s" if small else ""}.webp" width="748" height="492" alt="{esc(p["x"]["alt"])}" {"loading=lazy" if small else ""}>'
    def tile(p):
        return f'<a class="item" href="{link(p)}">{img(p)}<small>{esc(p["nome"])}</small><h3>{esc(p["titolo"])}</h3><p>{esc(p["chi"] or p["sottotitolo"])}</p></a>'
    def table(fp):
        rows=''
        order=sorted(teams,key=lambda t:-float(t['dati']['Fantapunti'].replace(',','.'))) if fp else teams
        for i,t in enumerate(order,1):
            d=t['dati']
            rows+=f'<tr><td>{i}</td><th scope="row"><a href="{link(t)}">{esc(t["nome"])}</a></th><td>{esc(d["Fantapunti" if fp else "Punti"])}</td></tr>'
        return f'<table aria-label="{"Fantapunti" if fp else "Campionato"}" id="rank{fp}" {"hidden" if fp else ""}><thead><tr><th>Pos.</th><th>Squadra</th><th>{"FP" if fp else "PT"}</th></tr></thead><tbody>{rows}</tbody></table>'
    rounds={}
    for t in teams:
        for m in t['partite']:
            pair=tuple(sorted([t['nome'],m['avversario']]))
            games=rounds.setdefault(m['giornata'],{})
            games.setdefault(pair,(t["nome"],m["avversario"],m['gol_fatti'],m['gol_subiti']))
    fixtures=options=''
    racconti={d['giornata']:d for d in cronache.leggi()}
    current=max(rounds)
    for r in sorted(rounds,reverse=True):
        options+=f'<option value="{r}">{r}ª giornata</option>'
        fixtures+=f'<div id="g{r}" class="scores" {"" if r==current else "hidden"}>'
        for a,z,x,y in rounds[r].values():
            fixtures+=f'<div><a href="{link(n.per_nome[a])}">{esc(a)}</a><strong>{x}–{y}</strong><a href="{link(n.per_nome[z])}">{esc(z)}</a></div>'
        fixtures+='</div>'
        if r in racconti:
            fixtures+=f'<a class="cronaca" data-g="{r}" href="cronache/{r:02}/" {"" if r==current else "hidden"}><small>La cronaca della {r}ª</small><h3>{esc(racconti[r]["titolo"])}&nbsp;→</h3></a>'
    archive=''.join(f'<article><img src="{v.id}/img/01-s.webp" loading="lazy" alt=""><div><small>{esc(v.nome)}</small><h3><a href="{v.id}/">{esc(v.pag[0]["titolo"])}</a></h3><a href="{v.id}/tavole/">Sfoglia</a>　<a href="{v.id}/{esc(v.info["pdf"])}" download>Scarica PDF</a></div></article>' for v in issues)
    speciale=next(v for v in issues if v.id=='natale-2026')
    for g in sorted(racconti,reverse=True):
        d=racconti[g]
        archive+=f'<article><img src="{cronache.immagine(d,speciale)[1]}" loading="lazy" alt=""><div><small>{g}ª giornata</small><h3><a href="cronache/{g:02}/">{esc(d["titolo"])}</a></h3></div></article>'
    subtitle=esc(info['giornata'])
    html=f"""<header class="mast"><div class="top"><span>{esc(info['stagione'])}　/　{subtitle}</span><a href="{n.id}/{esc(info['pdf'])}" download>↓ Scarica il numero</a></div>
    <a class="logo" href="./">La Gazzetta del Fantabebeto</a>
    <nav aria-label="Sezioni"><a href="#contenuto">Prima pagina</a><a href="#squadre">Squadre</a><a href="#classifica">Classifica</a><a href="#risultati">Risultati</a>{"<a href=cronache/>Cronache</a>" if racconti else ""}<a href="#curiosita">Curiosità</a><a href="#edicola">Edicola</a></nav></header>
    <main id="contenuto"><div class="opening"><a class="lead" href="{link(cover)}">{img(cover,False)}
    <small>{esc(n.nome)}　 /　 {len(n.pag)} pagine</small><h1>{esc(cover['titolo'])}</h1>
    <p>{esc(cover['sottotitolo'])}</p><b>Leggi il numero →</b></a>
    <aside id="classifica"><h2>Classifica</h2><div class="switch"><button data-rank="0" aria-pressed="true">Campionato</button><button data-rank="1" aria-pressed="false">Fantapunti</button></div>{table(0)}{table(1)}
    <a class="compare" href="#risultati">Tutti i risultati ↓</a></aside></div>
    <section id="curiosita"><h2>Fuori campo <em>Storie e curiosità</em></h2><div class="stories">{''.join(tile(p) for p in stories)}</div></section>
    <section id="risultati"><h2>Risultati <select aria-label="Scegli giornata">{options}</select></h2>{fixtures}
    <p class="note">Il punteggio segue l’ordine delle squadre mostrato, indipendentemente dal campo. <span id="nota7" hidden>Risultati della 7ª ricostruiti dalla classifica dopo cinque incontri.</span></p></section>
    <section id="squadre"><h2>Le squadre <em>{esc(info['incontri'])}</em></h2><div class="clubs">{''.join(tile(p) for p in teams)}</div></section>
    <section id="edicola"><h2>Edicola <em>Archivio dei numeri</em></h2><div class="numeri-edicola">{archive}</div></section></main>
    <footer>La Gazzetta del Fantabebeto · Satira fra fantallenatori <a href="#contenuto">Torna in alto ↑</a></footer>
    <script defer src="assets/portale.js"></script>"""
    return b.pagina(b.NOME,cover['sottotitolo'],html,'','',n.id+'/vignette/01.jpg',classe='portale').replace('</head>','<link rel="stylesheet" href="assets/portale.css"></head>')
if __name__=='__main__':
    b.main()
    issues=sorted((b.Numero(f.parent) for f in b.ROOT.glob('*/numero.json')),key=lambda n:n.info['data'],reverse=True)
    cronache.genera(issues)
    b.scrivi(b.ROOT/'index.html',front(issues))
