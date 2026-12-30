"""Où sont les fichiers : brut/ (fichiers téléchargés, jamais dans le dépôt) et donnees/ (tables calculées, dans le dépôt)."""
import os
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
BRUT, DONNEES = RACINE + 'brut/', RACINE + 'donnees/'
os.makedirs(BRUT + 'insolite', exist_ok=True)
