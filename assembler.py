#!/usr/bin/env python3
"""Assemble le site dans site/. Python seul suffit, sans bibliothèque à installer.

  site/index.html + donnees.js   l'outil en ligne
  site/au-beau-fixe.html         le même, en un seul fichier à garder
  site/decouvrir.html            l'outil aussi : l'adresse donnée dans les messages et les posts
  site/presentation.html         la page de présentation
"""
import base64, pathlib, shutil
R = pathlib.Path(__file__).parent; S = R / 'site'; lire = lambda p: (R / p).read_text(encoding='utf-8')
version = lire('VERSION').strip()
police = base64.b64encode((R / 'src/gabarito.woff2').read_bytes()).decode()
FACE = "@font-face{font-family:Gabarito;font-weight:400 900;font-display:%s;src:url(data:font/woff2;base64," + police + ") format('woff2')}"
donnees = 'window.DONNEES="' + base64.b64encode((R / 'donnees/outil.bin').read_bytes()).decode() + '"'
balise = lambda x: '<script>\n' + x.replace('</script', '<\\/script') + '\n</script>\n'
PARTAGE = '''<meta name="description" content="À chaque commune de France, ce qui la rend fière : une carte en montgolfières, une carte postale à imprimer.">
<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:title" content="Au beau fixe : 34 868 communes, chacune a de quoi être fière">
<meta property="og:description" content="Cherchez la vôtre. La carte de France des bonnes nouvelles, tirées des données publiques.">
<meta property="og:image" content="https://sandrineanne.github.io/au-beau-fixe/images/partage.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
'''
page = lire('src/page.html').replace('/*POLICE*/', FACE % 'block').replace('</title>\n', '</title>\n' + PARTAGE, 1)
avant = balise(lire('src/earcut.min.js')) + balise('if(typeof earcut!=="function")window.earcut=earcut.default||earcut.earcut;') + balise(lire('src/scenes.js') + '\n' + lire('src/phrases.js') + '\n' + lire('src/papier.js')) + balise(f'window.SITE="{version}";window.NUMERO="{version}"')
moteur = balise(lire('src/app.js'))
shutil.rmtree(S, ignore_errors=True); S.mkdir()
(S / 'index.html').write_text(page.replace('<!--SCRIPTS-->', avant + '<script src="donnees.js"></script>\n' + moteur), encoding='utf-8')
shutil.copy(S / 'index.html', S / 'decouvrir.html')
(S / 'donnees.js').write_text(donnees, encoding='utf-8')
(S / 'au-beau-fixe.html').write_text(page.replace('<!--SCRIPTS-->', avant + balise(donnees) + moteur), encoding='utf-8')
import json
ballons = json.loads(lire('page/ballons.json'))
d = lire('page/presentation.html').replace('/*POLICE*/', FACE % 'swap').replace('{{VERSION}}', version).replace('{{PAYS}}', lire('page/pays.txt').strip())
for k, b in enumerate(ballons): d = d.replace('{{BALLON%d}}' % k, b)
assert '{{' not in d, 'une case de la page de présentation est restée vide'
(S / 'presentation.html').write_text(d, encoding='utf-8')
shutil.copytree(R / 'images', S / 'images'); (S / '.nojekyll').touch()
print(f'Au beau fixe {version} :', ', '.join(f'{p.name} {p.stat().st_size / 1e6:.1f} Mo' for p in sorted(S.iterdir()) if p.is_file() and p.stat().st_size > 1e4))
