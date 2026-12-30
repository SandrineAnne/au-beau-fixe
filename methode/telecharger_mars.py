from chemins import BRUT, DONNEES
import urllib.request, urllib.parse, json, re, time
Z=BRUT + 'insolite/'
def g(cql, n=0):
    u='https://data.geopf.fr/wfs/ows?service=WFS&version=2.0.0&request=GetFeature&typenames=BDTOPO_V3:cours_d_eau&outputFormat=application/json&srsName=EPSG:4326&count=200&startIndex=%d&CQL_FILTER=%s'%(n,urllib.parse.quote(cql))
    for _ in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=100))
        except Exception as e: print(e, flush=True); time.sleep(4)
F=[]
for a,b in {'La Loire':'Loire Valles','Le Doubs':'Dubis Vallis','Le Lot':'Oltis Valles','L\'\'Oise':'Isara Valles','La Meuse':'Mosa Vallis','La Marne':'Matrona Vallis','Le Var':'Varus Valles','La Sambre':'Sabis Vallis','La Somme':'Samara Valles','L\'\'Allier':'Elaver Vallis'}.items():
    r=g("toponyme ILIKE '%s'"%a) or {'features':[]}; r2=g("toponyme ILIKE '%s'"%a.replace("L''","l''").replace('La ','la ').replace('Le ','le ')) if not r['features'] else r
    for f in r2['features']: print(a, f['properties'].get('toponyme'), f['properties'].get('code_hydrographique'), f['properties'].get('importance'), len(json.dumps(f['geometry']))); f['properties']={'riv':a.replace("''","’"),'mars':b,'top':f['properties'].get('toponyme'),'imp':f['properties'].get('importance'),'ch':f['properties'].get('code_hydrographique')}; F.append(f)
json.dump({'type':'FeatureCollection','features':F},open(Z+'rivieres.geojson','w'))
