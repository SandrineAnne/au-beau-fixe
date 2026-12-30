"""Étape 3 — Contours communaux en projection, outre-mer ramené près de l'Hexagone, puis simplification."""
from chemins import BRUT, DONNEES
import geopandas as gpd, pandas as pd, numpy as np, json, subprocess
from shapely.affinity import affine_transform
O = DONNEES
g = gpd.read_file(O+'communes.gpkg').set_crs(4326, allow_override=True); g['geometry'] = g.geometry.make_valid()
m = g[~g.code.str.startswith('97')].to_crs(2154)
# chaque territoire d'outre-mer : projection locale, facteur, position (km Lambert) — colonne à l'ouest, comme des îles que l'on rejoint
OM = {'971': (5490, 1.6, 40, 6975), '972': (5490, 1.6, 40, 6830), '973': (2972, .34, 40, 6680), '974': (2975, 1.35, 40, 6530), '976': (4471, 1.9, 40, 6400)}
L = [m]
for d, (epsg, k, x, y) in OM.items():
    t = g[g.code.str.startswith(d)].to_crs(epsg); b = t.total_bounds; cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
    t['geometry'] = [affine_transform(p, [k, 0, 0, k, x*1000-cx*k, y*1000-cy*k]) for p in t.geometry]; L.append(gpd.GeoDataFrame(pd.DataFrame(t), geometry='geometry', crs=2154)); print(d, len(t), [round(v/1000) for v in t.total_bounds])
a = pd.concat(L); a = gpd.GeoDataFrame(a, geometry='geometry', crs=2154); a['geometry'] = a.geometry.map(lambda p: p if p.geom_type in ('Polygon', 'MultiPolygon') else max(p.geoms, key=lambda q: q.area))
a.to_file(O+'plan.geojson', driver='GeoJSON'); print(a.total_bounds, len(a))
p = a.set_index('code').geometry.map(lambda q: max(q.geoms, key=lambda z: z.area) if q.geom_type == 'MultiPolygon' else q).representative_point()
from shapely.ops import polylabel
def coeur(q):
    try: return polylabel(q, 300)
    except Exception: return q.representative_point()
big = a.set_index('code').geometry.map(lambda q: max(q.geoms, key=lambda z: z.area) if q.geom_type == 'MultiPolygon' else q)
c = big.map(coeur); pd.DataFrame({'x': [q.x for q in c], 'y': [q.y for q in c]}, index=c.index).to_parquet(O+'centres.parquet')
