#!/usr/bin/env python3
"""Essaie le site assemblé dans un vrai navigateur. Un seul échec : rien n'est mis en ligne."""
import functools, http.server, os, pathlib, sys, threading
from playwright.sync_api import sync_playwright
S = pathlib.Path(__file__).resolve().parent.parent / 'site'; echecs = []
def verifie(quoi, ok, detail=''):
    print('oui ' if ok else 'NON ', quoi, detail); ok or echecs.append(quoi)
class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muet, directory=str(S))); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/'
def ouvre(b, adresse, **k):
    pg = b.new_page(accept_downloads=True, **k); pg.erreurs, pg.dehors = [], []
    pg.on('pageerror', lambda e: pg.erreurs.append(str(e)[:200])); pg.on('request', lambda r: r.url.startswith(('http://127.0.0.1', 'file:', 'data:', 'blob:')) or pg.dehors.append(r.url)); pg.goto(adresse); return pg
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome' if os.environ.get('CI') else None, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for nom, adresse in (('en ligne', URL), ('adresse des posts', URL + 'decouvrir.html'), ('fichier unique', (S / 'au-beau-fixe.html').as_uri())):
        pg = ouvre(b, adresse + '#45155', viewport={'width': 1280, 'height': 820}); pg.wait_for_function('window.CARTE', timeout=120000)
        verifie(f'{nom} : 34 868 communes', pg.evaluate('CARTE.N') == 34868)
        verifie(f'{nom} : chaque commune a une fierté', pg.evaluate('(()=>{for(let i=0;i<CARTE.N;i++)if(!CARTE.lignesDe(i).length)return CARTE.noms[i];return ""})()') == '')
        pg.wait_for_selector('[data-postale]', timeout=60000); verifie(f'{nom} : le lien direct ouvre Gien', 'Gien' in pg.inner_text('#corps'))
        pg.click('[data-postale]'); pg.wait_for_timeout(800); pg.click('#pa-r'); pg.wait_for_timeout(1500)
        with pg.expect_download(timeout=60000) as d: pg.click('#pa-1')
        chemin = d.value.path(); verifie(f'{nom} : la carte postale sort en PDF', open(chemin, 'rb').read(5) == b'%PDF-' and os.path.getsize(chemin) > 50000)
        verifie(f'{nom} : aucune erreur', not pg.erreurs, pg.erreurs); verifie(f'{nom} : rien ne sort du navigateur', not pg.dehors, pg.dehors[:3]); pg.close()
    phrases = ouvre(b, URL); phrases.wait_for_function('window.CARTE', timeout=120000)
    verifie('aucune phrase incomplète', phrases.evaluate('(()=>{let n=0;for(let i=0;i<CARTE.N;i+=7)for(const j of CARTE.lignesDe(i))if(/undefined|NaN|null|[{}]/.test(CARTE.dire(i,j)+CARTE.fait(i,j)))n++;return n})()') == 0); phrases.close()
    for l in (1280, 390):
        pg = ouvre(b, URL + 'presentation.html', viewport={'width': l, 'height': 800}); verifie(f'page de présentation, {l} px : rien ne dépasse', pg.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        manque = pg.evaluate("Promise.all([...document.images].map(i=>fetch(i.src).then(r=>r.ok?'':i.src))).then(l=>l.filter(Boolean))"); verifie(f'page de présentation, {l} px : toutes les images sont là', not manque, manque); pg.close()
    for l, h in ((1280, 760), (390, 780)):
        pg = ouvre(b, URL + 'presentation.html', viewport={'width': l, 'height': h}); coin = "(()=>{const c=document.getElementById('ciel'),d=c.getContext('2d').getImageData(3,3,1,1).data;return [d[0],d[1],d[2]].join()})()"
        pg.wait_for_function(f"{coin} === '200,205,215'", timeout=20000); pg.wait_for_function(f"{coin} === '255,209,42'", timeout=30000); verifie(f'ouverture, {l} px : le jour se lève sur toute la page', not pg.erreurs, pg.erreurs)
        verifie(f'ouverture, {l} px : rien ne sort du navigateur', not pg.dehors, pg.dehors[:3]); pg.close()
    # l'esprit de l'outil : aucune compétition, dans aucune des 34 868 communes
    pg = ouvre(b, URL, viewport={'width': 1280, 'height': 820}); pg.wait_for_function('window.CARTE', timeout=120000)
    trop = pg.evaluate("""(()=>{const l=new Set(),r=/podium|en tête|de tête|premières? (place|du|de la|des)|classement|\\b\\d+e (du|de la|des|sur)\\b|devant (les|toutes)|meilleure? (du|de la|des)/i;for(let i=0;i<CARTE.N;i++)for(const j of CARTE.lignesDe(i)){const s=CARTE.fait(i,j)+' '+CARTE.rang(i,j)+' '+CARTE.dire(i,j);if(r.test(s)&&l.size<5)l.add(CARTE.noms[i]+' : '+s)}return [...l]})()""")
    verifie('aucun rang, aucun podium, nulle part', not trop, trop); pg.close()
    # pour tout le monde : clavier, version texte, confort de lecture, règles WCAG vérifiables par une machine
    AXE = (pathlib.Path(__file__).parent / 'axe.min.js').read_text(encoding='utf-8')
    def regles(pg, ou):
        pg.evaluate('window.axe||0') or pg.evaluate(AXE); l = pg.evaluate("async()=>(await axe.run(document,{resultTypes:['violations'],runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']})).violations.map(v=>v.id+' : '+v.nodes[0].html.slice(0,90))"); verifie(f'accessibilité, {ou}', not l, l)
        l = pg.evaluate("""()=>{const o=[];for(const e of document.querySelectorAll('#pan button,#outils button,#confort button,#vol button,#texte button')){const r=e.getBoundingClientRect();if(!r.width||e.closest('[inert]')||e.classList.contains('lien'))continue;if(r.height<37||r.width<34)o.push((e.id||e.textContent.slice(0,20))+' '+Math.round(r.width)+'x'+Math.round(r.height))}if(document.documentElement.scrollWidth>innerWidth)o.push('la page dépasse');for(const e of document.querySelectorAll('#pan,#corps,#texte,#confort[open]'))if(e.scrollWidth>e.clientWidth+1)o.push('#'+e.id+' dépasse de '+(e.scrollWidth-e.clientWidth));return o}"""); verifie(f'boutons et largeurs, {ou}', not l, l[:6])
    for l, h in ((1366, 768), (390, 844), (360, 640)):
        pg = ouvre(b, URL, viewport={'width': l, 'height': h}); pg.wait_for_function('window.CARTE', timeout=120000); pg.evaluate('CARTE.aube=1'); pg.wait_for_function("!document.querySelector('#attente')", timeout=60000); regles(pg, f'accueil, {l} px')
        pg.evaluate("CARTE.fiche(CARTE.codes.indexOf('45155'))"); pg.wait_for_timeout(1500); regles(pg, f'fiche, {l} px'); verifie(f'le titre de la page suit la commune, {l} px', pg.title().startswith('Gien'))
        pg.click('#confortbt'); regles(pg, f'réglages, {l} px'); pg.check('#cf-t'); pg.check('#cf-c'); pg.check('#cf-m'); pg.click('#cf-x'); pg.wait_for_timeout(800); regles(pg, f'fiche, grand texte et contraste, {l} px'); pg.click('[data-accueil]'); pg.wait_for_timeout(500); regles(pg, f'accueil, grand texte et contraste, {l} px')
        pg.evaluate("localStorage.setItem('fiertes-aide','1')"); pg.reload(); pg.wait_for_function('window.CARTE', timeout=120000); verifie(f'les réglages sont gardés, {l} px', pg.evaluate("['grandtexte','contraste','calme'].every(c=>document.body.classList.contains(c))"))
        pg.click('#confortbt'); pg.click('#cf-l'); pg.fill('#tx-q', 'Tigy'); regles(pg, f'version texte, {l} px'); verifie(f'version texte : Tigy et ses fiertés, {l} px', 'Tigy' in pg.inner_text('#tx-l > li:first-child h3') and pg.locator('#tx-l > li:first-child ul li').count() > 1); verifie(f'aucune erreur, {l} px', not pg.erreurs, pg.erreurs); pg.close()
    pg = ouvre(b, URL, viewport={'width': 1366, 'height': 768}); pg.wait_for_function('window.CARTE', timeout=120000); pg.keyboard.press('Tab'); verifie('le premier Tab propose la version texte', pg.evaluate('document.activeElement.id') == 'evite'); pg.keyboard.press('Enter'); verifie('et l’ouvre', pg.evaluate('document.activeElement.id') == 'tx-h'); pg.wait_for_timeout(13000); verifie('la prise en main ne s’ouvre pas par-dessus la lecture', pg.evaluate("document.querySelector('#aide').hidden") and pg.evaluate('document.activeElement.id') == 'tx-h'); pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Enter'); verifie('et on en revient', pg.evaluate("document.querySelector('#texte').hidden"))
    pg.focus('#q'); pg.keyboard.type('Gien'); pg.keyboard.press('Enter'); pg.wait_for_timeout(600); verifie('au clavier, chercher mène à la fiche', pg.evaluate('document.activeElement.id') == 'titre' and 'Gien' in pg.inner_text('#titre')); pg.close()
    pg = b.new_page(viewport={'width': 1280, 'height': 800}); pg.erreurs = []; pg.on('pageerror', lambda e: pg.erreurs.append(str(e)[:200])); pg.add_init_script("const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}"); pg.goto(URL + '#45155'); pg.wait_for_selector('#tx-l h3', timeout=120000)
    verifie('sans carte possible, la version texte prend le relais', 'Gien' in pg.inner_text('#tx-l') and not pg.erreurs, pg.erreurs); pg.close()
    pg = ouvre(b, URL + 'presentation.html'); pg.fill('#q', 'Tigy'); pg.click('form .b'); pg.wait_for_function('window.CARTE', timeout=120000); pg.wait_for_selector('[data-postale]', timeout=60000); verifie('la recherche de la présentation mène à la commune', 'Tigy' in pg.inner_text('#corps')); b.close()
srv.shutdown(); print('\nTout va bien.' if not echecs else f'\n{len(echecs)} échec(s) : ' + ', '.join(echecs)); sys.exit(bool(echecs))
