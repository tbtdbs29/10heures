# Importation des bibliothèques nécessaires
import os
import pandas as pd
import unicodedata
# Configuration de pandas pour éviter les warnings ('replace' bientôt obsolète)
pd.set_option('future.no_silent_downcasting', True)


# Lecture du fichier CSV
in_path = "./questionnaire.csv"
if not os.path.exists(in_path):
    raise FileNotFoundError(f"Fichier introuvable : {in_path}")
x = pd.read_csv(in_path)


# Fonctions de normalisation spécifiques
def _normalize_platforms(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'youtube / youtube music': 'youtube',
    }
    mapped = [mapping.get(p, p) for p in parts]
    return ';'.join(mapped)

def _normalize_styles(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'country':      'country',
        'electro':      'electronic',
        'indie':        'indie',
        'jazz':         'jazz',
        'pop':          'pop',
        'rap':          'rap',
        'reaggae':      'reggae',
        'rnb':          'rnb',
        'rock':         'rock',
        'classique':    'classical',
        'house':        'house',
        'metal':        'metal',
        'disco':        'disco',
        'shatta':       'shatta',
        'reggaeton':    'reggaeton',
        'techno':       'techno',
    }
    mapped = [mapping.get(p, 'other') for p in parts]
    return ';'.join(mapped)

def _normalize_devices(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'telephone': 'phone',
        'ordinateur': 'computer',
        'tablette': 'tablet',
    }
    mapped = [mapping.get(p, 'other') for p in parts]
    return ';'.join(mapped)

def _normalize_listening_moments(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'en voiture':           'car',
        'en faisant du sport':  'sport',
        'en travaillant':       'work',
        'au calme':             'calm'
    }
    mapped = [mapping.get(p, 'other') for p in parts]
    return ';'.join(mapped)

def _normalize_listening_slots(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'le matin (6h a 12h)':  'morning',
        'le midi (12h a 14h)':  'noon',
        'le soir (14h a 22h)':  'evening',
        'la nuit (22h a 6h)':   'night',
        'toute la journee':     'all_day'
    }
    mapped = [mapping.get(p, 'other') for p in parts]

    # Conserver l'ordre mais dédupliquer
    seen = set()
    uniq = []
    for m in mapped:
        if m not in seen:
            seen.add(m)
            uniq.append(m)

    # Si "all_day" est présent, renvoyer uniquement "all_day"
    if 'all_day' in uniq:
        return 'all_day'

    return ';'.join(uniq)

def _normalize_preferred_languages(cell):
    if cell == 'no_answer':
        return cell
    parts = [p.strip() for p in str(cell).split(';') if p.strip() != '']
    if not parts:
        return 'other'
    mapping = {
        'francais': 'french',
        'anglais':  'english',
        'espagnol': 'spanish',
    }
    mapped = [mapping.get(p, 'other') for p in parts]
    return ';'.join(mapped)


if x is not None:
    # Suppression des colonnes inutiles
    x = x.drop(x.columns[:2], axis=1)
    x = x.drop(x.columns[14], axis=1)
    x = x.drop(x.columns[-1], axis=1)

    # Renommage des colonnes
    x.rename(columns={x.columns[0] : "use_platforms"}, inplace=True)
    x.rename(columns={x.columns[1] : "platforms"}, inplace=True)
    x.rename(columns={x.columns[2] : "daily_time"}, inplace=True)
    x.rename(columns={x.columns[3] : "styles"}, inplace=True)
    x.rename(columns={x.columns[4] : "devices"}, inplace=True)
    x.rename(columns={x.columns[5] : "listening_moments"}, inplace=True)
    x.rename(columns={x.columns[6] : "listening_frequency"}, inplace=True)
    x.rename(columns={x.columns[7] : "listening_slots"}, inplace=True)
    x.rename(columns={x.columns[8] : "preferred_languages"}, inplace=True)
    x.rename(columns={x.columns[9] : "follows_latest_releases"}, inplace=True)
    x.rename(columns={x.columns[10]: "discovers_artists_regularly"}, inplace=True)
    x.rename(columns={x.columns[11]: "discovers_styles_regularly"}, inplace=True)
    x.rename(columns={x.columns[12]: "preferred_duration"}, inplace=True)
    x.rename(columns={x.columns[13]: "preferred_lyrics"}, inplace=True)
    x.rename(columns={x.columns[14]: "age_group"}, inplace=True)
    x.rename(columns={x.columns[15]: "gender"}, inplace=True)
    x.rename(columns={x.columns[16]: "professional_status"}, inplace=True)
    x.rename(columns={x.columns[17]: "professional_sector"}, inplace=True)

    # Remplacement des valeurs manquantes par "no_answer"
    x.fillna('no_answer', inplace=True)

    # Nettoyage et normalisation des données
    for col in x:
        # Normalisation de base : minuscules, suppression des espaces, gestion des accents et des valeurs manquantes
        x[col] = x[col].astype(str).str.strip().str.lower()
        x[col] = x[col].apply(lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii'))

        # Remplacement des valeurs spécifiques par des codes normalisés
        x.loc[x[col] == 'oui', col] = 1
        x.loc[x[col] == 'non', col] = 0
        x.loc[x[col] == 'autre', col] = 'other'
        x.loc[x[col] == 'ne se prononce pas', col] = 'no_opinion'

        if col == 'platforms':
            x[col] = x[col].apply(_normalize_platforms)

            x[col] = x[col].astype(str).str.replace('youtube / youtube music', 'youtube')

        if col == 'daily_time':
            x[col] = x[col].replace({'30 minutes ou moins' : 'lte_30', '1 heure ou moins' : '0.5_1e', '2 heures ou moins' : '1_2e', '4 heures ou moins' : '2_4e', '6 heures et plus' : 'gt_4'})

        if col == 'styles':
            x[col] = x[col].apply(_normalize_styles)

        if col == 'devices':
            x[col] = x[col].apply(_normalize_devices)

        if col == 'listening_moments':
            x[col] = x[col].apply(_normalize_listening_moments)

        if col == 'listening_frequency':
            x[col] = x[col].replace({'plusieurs fois par jours' : 'daily', 'plusieurs fois par semaines' : 'weekly', 'plusieurs fois par mois' : 'monthly', 'moins d''une fois par mois' : 'rarely'})

        if col == 'listening_slots':
            x[col] = x[col].apply(_normalize_listening_slots)

        if col == 'preferred_languages':
            x[col] = x[col].apply(_normalize_preferred_languages)

        if col == 'discovers_artists_regularly':
            x[col] = x[col].replace({'decouvrir regulierement': 1, 'toujours les memes musiques': 0})

        if col == 'preferred_duration':
            x[col] = x[col].replace({'moins de 1 minute 30' : 'lte_90', 'de 1 minute 30 a 3 minutes' : '90_180e', 'de 3 minutes a 5 minutes' : '180_300e', 'plus de 5 minutes' : 'gt_300'})

        if col == 'preferred_lyrics':
            x[col] = x[col].replace({1 : 'with', 0: 'without', 'neutre' : 'neutral'})

        if col == 'age_group':
            x[col] = x[col].replace({'17 ans et moins' : 'lt_18', '18 - 25 ans' : '18_25', '26- 35 ans' : '26_35', '36 - 45 ans' : '36_45', '46 - 55 ans' : '46_55', '55 ans et plus' : 'gt_55'})

        if col == 'gender':
            x[col] = x[col].replace({'homme' : 'male', 'femme' : 'female', 'non-binaire' : 'non_binary'})

        if col == 'professional_status':
            x[col] = x[col].replace({'actif': 'employee', 'etudiant': 'student', 'sans emploi': 'unemployed'})

        if col == 'professional_sector':
            x[col] = x[col].replace({'secteur primaire (agriculture, peche, sylviculture, extraction miniere, chasse...)' : 'primary_sector','secteur secondaire (industrie, construction, ...)' : 'secondary_sector', 'secteur secondaire (industrie, construction, agroalimentaire, artisanat de production, energie...)' : 'secondary_sector', 'secteur tertiaire (commerce, transport, sante, education, administration, banque, tourisme, culture, loisirs)' : 'tertiary_sector'})


# Exportation du DataFrame nettoyé vers un nouveau fichier CSV
out_path = "./questionnaire_cleaned.csv"
if not os.path.exists(out_path):
    x.to_csv(out_path, index=False)
else:
    os.remove(out_path)
    x.to_csv(out_path, index=False)