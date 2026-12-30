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
    pg = ouvre(b, URL + 'presentation.html'); pg.fill('#q', 'Tigy'); pg.click('form .b'); pg.wait_for_function('window.CARTE', timeout=120000); pg.wait_for_selector('[data-postale]', timeout=60000); verifie('la recherche de la présentation mène à la commune', 'Tigy' in pg.inner_text('#corps')); b.close()
srv.shutdown(); print('\nTout va bien.' if not echecs else f'\n{len(echecs)} échec(s) : ' + ', '.join(echecs)); sys.exit(bool(echecs))
