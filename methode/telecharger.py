"""Télécharge dans brut/ les fichiers listés dans sources.txt : près de 10 Go, une bonne heure.

Une ligne = le nom du fichier, puis une adresse ou un identifiant de ressource data.gouv.fr (toujours sa dernière version).
Pour ne prendre que certains fichiers : python3 methode/telecharger.py epv.csv festivals.csv"""
import concurrent.futures as cf, os, subprocess, sys, zipfile
from chemins import BRUT
def prend(ligne):
    nom, adresse = ligne.split(); adresse = adresse if adresse.startswith('http') else 'https://www.data.gouv.fr/api/1/datasets/r/' + adresse
    if os.path.exists(BRUT + nom): return nom, 'déjà là'
    r = subprocess.run(['curl', '-sfL', '-m', '3000', '--retry', '3', '-A', 'Mozilla/5.0', '-o', BRUT + nom, '-w', '%{http_code} %{size_download}', adresse], capture_output=True, text=True); return nom, r.stdout
if __name__ == '__main__':
    L = [l for l in open(os.path.dirname(os.path.abspath(__file__)) + '/sources.txt') if l.strip() and not l.startswith('#') and (len(sys.argv) < 2 or l.split()[0] in sys.argv[1:])]
    with cf.ThreadPoolExecutor(6) as ex:
        for nom, dit in ex.map(prend, L): print(nom, dit, flush=True)
    os.makedirs(BRUT + 'z', exist_ok=True)
    for a in ('bpe.zip', 'pop_hist.zip', 'eau2025.zip', 'fibre_com.zip'):
        if os.path.exists(BRUT + a): zipfile.ZipFile(BRUT + a).extractall(BRUT + 'z')
