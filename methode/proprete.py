"""Remise en forme des noms propres venus des fichiers publics (casse, accents, abréviations). Aucun chiffre n'est touché ici."""
from chemins import BRUT, DONNEES
import re
UNESCO = {'Bassin Minier du Nord': 'le bassin minier du Nord-Pas de Calais', 'Beffrois': 'les beffrois de Belgique et de France', 'Fortifications': 'les fortifications de Vauban', 'L’œuvre': 'l’œuvre architecturale de Le Corbusier', 'Sites Palaf': 'les sites palafittiques préhistoriques autour des Alpes',
 'Sites Préh': 'les sites préhistoriques et grottes ornées de la vallée de la Vézère', 'Coteaux': 'les coteaux, maisons et caves de Champagne', 'les Climats': 'les climats du vignoble de Bourgogne', 'de la Grande Saline': 'les salines de Salins-les-Bains et d’Arc-et-Senans', 'Nice': 'Nice, la ville de la villégiature d’hiver de Riviera',
 'Vichy': 'les grandes villes d’eaux d’Europe, dont Vichy', 'Grotte': 'la grotte Chauvet-Pont d’Arc', 'Ville Fortifiée': 'la ville fortifiée historique de Carcassonne', 'Arles': 'les monuments romains et romans d’Arles', 'Cathédrale de Bourges': 'la cathédrale de Bourges', 'Cathédrale de Chartres': 'la cathédrale de Chartres',
 'Abbaye': 'l’abbaye cistercienne de Fontenay', 'Golfe': 'le golfe de Porto, la calanche de Piana, le golfe de Girolata et la réserve de Scandola', 'Pont du Gard': 'le pont du Gard', 'Juridiction': 'la juridiction de Saint-Émilion', 'le Phare': 'le phare de Cordouan', 'Val de Loire': 'le Val de Loire, entre Sully-sur-Loire et Chalonnes',
 'les Causses': 'les Causses et les Cévennes, paysage de l’agropastoralisme méditerranéen', 'Place Stanislas': 'les places Stanislas, de la Carrière et d’Alliance', 'Haut Lieu': 'la chaîne des Puys et la faille de Limagne', 'Site Historique': 'le site historique de Lyon', 'le Havre': 'la ville reconstruite par Auguste Perret',
 'Palais et Parc de F': 'le palais et le parc de Fontainebleau', 'Palais et Parc de V': 'le palais et le parc de Versailles', 'Provins': 'Provins, ville de foire médiévale', 'Cité Ép': 'la cité épiscopale d’Albi', 'Centre Historique': 'le centre historique d’Avignon, palais des Papes et pont compris', 'Théâtre': 'le théâtre antique et l’arc de triomphe d’Orange',
 'Abbatiale': 'l’abbatiale de Saint-Savin-sur-Gartempe', 'Pitons': 'les pitons, cirques et remparts de l’île de La Réunion', 'Strasbourg': 'la Grande-Île et la Neustadt de Strasbourg', 'Bordeaux': 'Bordeaux, port de la Lune', 'Paris': 'les rives de la Seine à Paris'}
ILL = {"d’henri": 'd’Henri', '«samten Dzong»': 'Samten Dzong', '«le Paraïs»': 'Le Paraïs', 'félix': 'Félix', 'descartes': 'Descartes', 'devinière': 'Devinière', 'denis': 'Denis', 'devos': 'Devos', 'jaurès': 'Jaurès', 'dugoujon': 'Dugoujon', 'denainvilliers': 'Denainvilliers', 'jean Moulin': 'Jean Moulin', 'Henri Iv': 'Henri IV', '"castello Marochetti"': 'castello Marochetti',
 'Bois- Guilbert': 'Bois-Guilbert', 'Talcy   Diane': 'Talcy, Diane', 'Talcy Diane': 'Talcy, Diane', 'Thorey -Lyautey': 'Thorey-Lyautey', 'Emaux': 'Émaux', 'Edmond': 'Edmond', 'Edouard': 'Édouard', 'Emile': 'Émile', 'Maison-Ecole': 'Maison-école', 'l’art Culinaire': 'l’art culinaire', 'Vaux-Sur-Seine': 'Vaux-sur-Seine', 'Vallée-Aux-Loups': 'Vallée-aux-Loups', 'demeure de Ronsard': 'Demeure de Ronsard', 'Presbytère du Saint Curé': 'Presbytère du saint curé'}
ACC = {'Andre': 'André', 'Frederic': 'Frédéric', 'Jaures': 'Jaurès', 'Francois': 'François', 'Cesar': 'César', 'Lurcat': 'Lurçat', 'Aurelie': 'Aurélie', 'Gravees': 'Gravées', 'Celimene': 'Célimène', 'Campelieres': 'Campelières', 'Rene': 'René', 'Pere': 'Père', 'Therese': 'Thérèse', 'Mace': 'Macé', 'Eugene': 'Eugène', 'Edouard': 'Édouard', 'Pilatre': 'Pilâtre', 'Genevieve': 'Geneviève', 'Abbe': 'Abbé', 'Exupery': 'Exupéry',
 'Valles': 'Vallès', 'Claveliere': 'Clavelière', 'Sacre': 'Sacré', 'Coeur': 'Cœur', 'Bx': 'Bienheureux', 'St': 'Saint', 'Ste': 'Sainte', 'Prive': 'privé', 'De': 'de', 'Du': 'du', 'Des': 'des', 'Communautaire': 'communautaire', "L'oasis": 'L’Oasis'}
def college(s):
    s = re.sub(r'^collège\s+', '', s); s = {'Nucera Louis': 'Louis Nucera', 'Institution Saint Oyend College Saint Oyend': 'Institution Saint-Oyend'}.get(s, s).replace('Groupe Scolaire ', '').replace(' - Site Meung', '')
    s = ' '.join('-'.join(ACC.get(w[:1].upper()+w[1:], w[:1].upper()+w[1:]) for w in m.split('-')) for m in s.split()); s = re.sub(r'\b(Saint|Sainte) (?=[A-Z])', r'\1-', s); s = s.replace('Notre Dame', 'Notre-Dame').replace('Notre-Dame-des-Anges', 'Notre-Dame-des-Anges').replace('Notre-Dame du Pont', 'Notre-Dame du Pont').replace('Anne-Saint-Joseph', 'Anne - Saint-Joseph').replace('Sacré Cœur', 'Sacré-Cœur'); return 'collège ' + s
def lieu(s):
    s = re.sub(r"['’]", '’', s); s = re.sub(r'(?<=\s)(D|L)’', lambda m: m[1].lower()+'’', s); s = re.sub(r'\b([dl])’([a-zéè])(\w*)', lambda m: m[0] if (m[2]+m[3]).lower() in ('art', 'histoire', 'études', 'etudes', 'atelier', 'hiver', 'archéologie', 'uniforme') else f'{m[1]}’{m[2].upper()}{m[3]}', s)
    s = re.sub(r'(?<=\s)(Et|À|Sur|Aux|Natale|Départemental|Départementale|Familiale|Municipal|Muséal|Muséographique|Royale|De|Du|Des)(?=\s)', lambda m: m[0].lower(), s); s = re.sub(r'\b(du|de|des|et|à) La (?=[A-ZÉ])', r'\1 la ', s) if 'Brède' not in s and 'Chesnaye' not in s and 'Trémoille' not in s and 'Fontaine' not in s and 'Devinière' not in s and 'devinière' not in s else s
    for a, b in ILL.items(): s = s.replace(a, b)
    return s
def propre(k, t):
    if not t: return t
    if k in ('g_epv', 'g_cinquante'): t = re.sub(r'^(?:Sasu?|Sarl|Eurl|Scop|Snc|Sa)\s+(?=\S)', '', t).replace('Faienceries', 'Faïenceries')
    if k == 'h_unesco': return next((v for a, v in UNESCO.items() if t.startswith(a)), t)
    if k == 'h_illustre': return lieu(t)
    if k == 'b_college': return college(t)
    if k == 'c_museefr': return '' if t.strip().lower() in ('musée', 'musee') else t
    if k in ('e_geoparc', 'e_biosphere'): return {'Unesco Global Geoparc de Haute-Provence': 'Haute-Provence', 'Chablais Géoparc Mondial Unesco': 'Chablais', 'Geopark Beaujolais': 'Beaujolais', 'Luberon Géoparc Mondial Unesco': 'Luberon', 'Geopark Armorique': 'Armorique', 'Géoparc Normandie-Maine': 'Normandie-Maine', "Géoparc des Monts d'Ardèche": 'monts d’Ardèche', 'Géoparc des Causses du Quercy': 'Causses du Quercy', 'Réserve de Biosphère du Mont Viso': 'mont Viso', 'Iles et de la Mer D’Iroise': 'îles et mer d’Iroise', 'Marais Audomarois': 'marais audomarois', 'Luberon Lure': 'Luberon-Lure'}.get(t, t)
    if k == 'e_pn': return {'Ecrins': 'Écrins', 'Guyane': 'Parc amazonien de Guyane'}.get(t, t)
    if k == 'e_pnr': return t.replace('D’Azur', 'd’Azur').replace("d'Emeraude", 'd’Émeraude')
    return t
if __name__ == '__main__':
    import pandas as pd; f = pd.read_parquet(DONNEES + 'fiertes.parquet')
    for k in ('h_unesco', 'h_illustre', 'b_college'):
        for t in sorted(set(f[f.k == k].t)): 
            p = propre(k, t)
            if p != t: print(k, '|', t, '→', p)
