from chemins import BRUT, DONNEES
import urllib.request, urllib.parse, json, time, sys
def q(s):
    for n in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(s), headers={'User-Agent': 'au-beau-fixe/1.0 (carte des communes)'}), timeout=70))['results']['bindings']
        except Exception as e: print('  ', e, flush=True); time.sleep(8)
Q = {
 'eponymes': 'SELECT ?c ?o ?oLabel ?t ?tLabel ?pLabel WHERE { ?m wdt:P374 ?c. ?o wdt:P138 ?m; wdt:P31 ?t. OPTIONAL{?o wdt:P17 ?p} SERVICE wikibase:label { bd:serviceParam wikibase:language "fr,en,mul". } }',
 'tableaux': 'SELECT ?c ?o ?oLabel ?aLabel ?n WHERE { ?m wdt:P374 ?c. ?o wdt:P180 ?m; wdt:P31 wd:Q3305213; wdt:P170 ?a. ?a wikibase:sitelinks ?n. SERVICE wikibase:label { bd:serviceParam wikibase:language "fr,en,mul". } }',
 'films': 'SELECT ?c ?o ?oLabel ?n ?d WHERE { ?m wdt:P374 ?c. ?o wdt:P915 ?m; wikibase:sitelinks ?n. OPTIONAL{?o wdt:P577 ?d} SERVICE wikibase:label { bd:serviceParam wikibase:language "fr,mul,en". } }',
}
for k, s in Q.items():
    r = q(s); r = r or []; json.dump([{a: b['value'] for a, b in x.items()} for x in r], open(BRUT + f'insolite/w_{k}.json', 'w')); print(k, len(r), flush=True)
