"""Curiosités de la BD TOPO de l'IGN (Géoplateforme, WFS) : cascades, lavoirs, sources, grottes, gorges, volcans, phares…"""
from chemins import BRUT, DONNEES
import json, sys, urllib.request, urllib.parse, concurrent.futures as cf, time, csv
W='https://data.geopf.fr/wfs/ows?'; O=BRUT + 'insolite/'
def page(l, d, cql=None, props='nature,nature_detaillee,toponyme,importance,insee_commune', n=5000):
    p=dict(SERVICE='WFS',VERSION='2.0.0',REQUEST='GetFeature',TYPENAMES='BDTOPO_V3:'+l,COUNT=n,STARTINDEX=d,OUTPUTFORMAT='application/json',PROPERTYNAME=props,SORTBY='cleabs')
    if cql: p['CQL_FILTER']=cql
    for k in range(5):
        try: return json.load(urllib.request.urlopen(W+urllib.parse.urlencode(p),timeout=180))['features']
        except Exception as e: err=e; time.sleep(3*(k+1))
    raise err
def tout(l, total, nom, cql=None, props='nature,nature_detaillee,toponyme,importance,insee_commune'):
    with cf.ThreadPoolExecutor(5) as ex: R=list(ex.map(lambda d: page(l,d,cql,props), range(0,total,5000)))
    L=[f['properties']|({'x':f['geometry']['coordinates'][0],'y':f['geometry']['coordinates'][1]} if f.get('geometry') and f['geometry']['type']=='Point' else {}) for r in R for f in r]; cols=sorted({k for x in L for k in x})
    with open(O+nom+'.csv','w',newline='') as g: w=csv.DictWriter(g,cols); w.writeheader(); w.writerows(L)
    print(nom,len(L),flush=True)
if __name__=='__main__':
    tout('detail_hydrographique',188045,'hydro'); tout('detail_orographique',182336,'oro',props='nature,toponyme,importance,insee_commune')
