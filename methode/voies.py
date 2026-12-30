"""Range le fichier TOPO des voies (DGFiP) dans une table légère, lue par 01c_recoins.py."""
import duckdb
from chemins import BRUT
Z = BRUT + 'insolite/'
duckdb.sql(f"""copy (select "code dep" dep, "code dep" d0, "code commune" cc, "nature de voie" nat, libelle lib, "type voie" tv, "code type topo" tt, annulation an, "code region" rg
  from read_csv('{Z}topo.csv.gz', delim=';', header=true, all_varchar=true, ignore_errors=true)) to '{Z}voies.parquet' (format parquet)""")
print('voies.parquet écrit')
