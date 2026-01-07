# Importation des bibliothèques nécessaires
import os
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.patheffects as path_effects


# Lecture du fichier CSV nettoyé
csv_path = "./questionnaire_cleaned.csv"
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"Fichier introuvable : {csv_path}")
x = pd.read_csv(csv_path)



# Renommage des modalités pour une meilleure lisibilité dans les graphiques

map_time = {
    'lte_30': '≤ 30 min', '0.5_1e': '30 min - 1h', '1_2e': '1h - 2h', '2_4e': '2h - 4h', 'gt_4': '> 4h'
}

map_styles = {
    'country': 'Country', 'electronic': 'Electronic', 'indie': 'Indie', 'jazz': 'Jazz', 'pop': 'Pop', 'rap': 'Rap', 'reggae': 'Reggae', 'rnb': 'RNB', 'rock': 'Rock', 'classical': 'Classical', 'house': 'House', 'metal': 'Metal', 'disco': 'Disco', 'shatta': 'Shatta', 'reggaeton': 'Reggaeton',  'techno': 'Techno', 'other': 'Other'
}

map_moments = {
    'car': 'Car', 'sport': 'Sport', 'work': 'Work', 'calm': 'Relaxing', 'other': 'Other', 'public_transport': 'Public Transport', 'housework': 'Housework'
}

map_frequency = {
    'daily': 'Daily', 'weekly': 'Weekly', 'monthly': 'Monthly','rarely': 'Rarely', 'plusieurs fois par semaine': 'Several times/week'
}

map_age = {
    'lt_18': 'Younger than 18 years', '18_25': '18 to 25 years old', '26_35': '26 to 35 yo', '36_45': '36 to 45 yo', '46_55': '46 to 55 yo', 'gt_55': '55 years and older', 'gte_55': '55 years and older'
}

map_status = {
    'student': 'Student', 'employee': 'Employed', 'unemployed': 'Unemployed', 'no_answer': 'No answer'
}

# Application des remplacements sur le DataFrame principal

if 'daily_time' in x.columns:
    x['daily_time'] = x['daily_time'].replace(map_time)

if 'styles' in x.columns:
    x['styles'] = x['styles'].replace(map_styles)

if 'listening_moments' in x.columns:
    x['listening_moments'] = x['listening_moments'].replace(map_moments)

if 'listening_frequency' in x.columns:
    x['listening_frequency'] = x['listening_frequency'].replace(map_frequency)

if 'age_group' in x.columns:
    x['age_group'] = x['age_group'].replace(map_age)

if 'professional_status' in x.columns:
    x['professional_status'] = x['professional_status'].replace(map_status)


# Valeurs à exclure des analyses
no_values = ['other', 'no_opinion', 'no_answer',"Other"]


# 1. Genres musicaux préférés par tranche d'âge

# Ordre d'affichage des tranches d'âge dans l'axe des abscisses
x_axes = ['Younger than 18 years', '18 to 25 years old', '26 to 35 yo', '36 to 45 yo', '46 to 55 yo', '55 years and older']

# Séparation des genres multiples
x['styles'] = x['styles'].str.split(';').apply(
    lambda lst: [s.strip() for s in lst if s and str(s).strip()]
)

styles_age = x[['styles', 'age_group']].explode('styles')
styles_age = styles_age.rename(columns={'styles': 'style'})

if not styles_age.empty:
    # Débarrassage de 'other' et 'no_answer' de la tranche d'âge
    mask_age = styles_age['age_group'].isin(no_values)
    mask_style = styles_age['style'].isin(no_values)
    styles_age = styles_age[~mask_age & ~mask_style]

    # Regroupement 'pop', 'Pop', 'POP' 
    map_styles_title = lambda s: map_styles.get(s.lower(), s.title())
    styles_age['style'] = styles_age['style'].apply(map_styles_title)

    styles_age = styles_age.groupby(['age_group', 'style']).size().unstack(fill_value=0)
    styles_age = styles_age.div(styles_age.sum(axis=1).replace(0, 1), axis=0).fillna(0).astype(float) * 100

    # Application du mapping (Traduction en Anglais)
    map_styles_title = lambda s: map_styles.get(s.lower(), s.title())
    styles_age.columns = [map_styles_title(col) for col in styles_age.columns]

    # Réorganisation des tranches d'âge pour un affichage cohérent
    x_order = [idx for idx in x_axes if idx in styles_age.index]
    others = [idx for idx in styles_age.index if idx not in x_order]
    styles_age = styles_age.reindex(x_order + others)
    
    fig, ax = plt.subplots(figsize=(18, 10))
    styles_age.plot(kind='bar', stacked=True, ax=ax, cmap='tab20', edgecolor='black', linewidth=0.5)

    # Titre et labels
    plt.title("Distribution of favorite music genres by age group (%)", fontsize=16, pad=20)
    plt.xlabel("Age Group", fontsize=13)
    plt.ylabel("Percentage (%)", fontsize=13)

    # Limites et légende
    plt.ylim(0, 100)
    plt.xticks(rotation=0)
    plt.legend(title="Music Genres", bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=11)
    plt.tight_layout(rect=[0, 0, 0.85, 1]) 

    for p in ax.patches:
        if p.get_height() > 3: 
            ax.text(p.get_x() + p.get_width() / 2, p.get_y() + p.get_height() / 2, f"{p.get_height():.1f}%", ha='center', va='center', fontsize=8, color='white', weight='bold', path_effects=[path_effects.withStroke(linewidth=2, foreground="black")])

    # Sauvegarde du graphique
    plt.savefig("./genre_par_age.png", dpi=200)
    plt.close()

    print("Graphique généré : ./genre_par_age.png")


# 2. Fréquence VS Temps d'écoute quotidien

frequency_time = x[['listening_frequency', 'daily_time']]

if not frequency_time.empty:
    # Débarrassage de 'other' et 'no_answer'
    mask_frequency = frequency_time['listening_frequency'].isin(no_values)
    mask_time = frequency_time['daily_time'].isin(no_values)
    frequency_time = frequency_time[~mask_frequency & ~mask_time]

    frequency_time = frequency_time.groupby(['listening_frequency', 'daily_time']).size().unstack(fill_value=0)
    frequency_time = frequency_time.div(frequency_time.sum(axis=1).replace(0, 1), axis=0).fillna(0).astype(float) * 100

    fig, ax = plt.subplots(figsize=(14, 9))
    frequency_time.plot(kind='bar', stacked=True, ax=ax, cmap='viridis', edgecolor='black', linewidth=0.5)

    # Titre et labels
    plt.title("Distribution of daily listening time by listening frequency (%)", fontsize=16, pad=20)
    plt.xlabel("Listening Frequency", fontsize=13)
    plt.ylabel("Percentage (%)", fontsize=13)

    # Limites et légende
    plt.ylim(0, 100)
    plt.xticks(rotation=0)
    plt.legend(title="Daily Listening Time", bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=11)
    plt.tight_layout(rect=[0, 0, 0.85, 1]) 

    for p in ax.patches:
        if p.get_height() > 3:
            ax.text(p.get_x() + p.get_width() / 2, p.get_y() + p.get_height() / 2, f"{p.get_height():.1f}%", ha='center', va='center', fontsize=9, color='white', weight='bold', path_effects=[path_effects.withStroke(linewidth=2, foreground="black")])

    # Sauvegarde du graphique
    plt.savefig("./frequence_vs_temps_ecoute.png", dpi=200)
    plt.close()

    print("Graphique généré : ./frequence_vs_temps_ecoute.png")


# 3. Moments d'écoute par statut professionnel

# Séparation des moments multiples
x['listening_moments'] = x['listening_moments'].str.split(';').apply(
    lambda lst: [s.strip() for s in lst if s and str(s).strip()]
)

moments_status = x[['listening_moments', 'professional_status']].explode('listening_moments')

if not moments_status.empty:
    # Débarrassage de 'other' et 'no_answer' du statut professionnel
    mask_status = moments_status['professional_status'].isin(no_values)
    moments_status = moments_status[~mask_status]

    # Application du mapping (Traduction en Anglais)
    map_moments_title = lambda s: map_moments.get(s.lower(), s.title())
    moments_status['listening_moments'] = moments_status['listening_moments'].apply(map_moments_title)

    moments_status = moments_status.groupby(['professional_status', 'listening_moments']).size().unstack(fill_value=0)
    moments_status = moments_status.div(moments_status.sum(axis=1).replace(0, 1), axis=0).fillna(0) * 100

    # Suppression des statuts professionnels 'no_answer'
    lignes = ['no_answer', 'No answer', 'No Answer'] 
    moments_status = moments_status.drop(lignes, axis=0, errors='ignore')
    
    # Réorganisation des colonnes pour un affichage cohérent
    cols = list(moments_status.columns)
    if 'Other' in cols:
        cols.remove('Other')
        cols.append('Other')
        mom_stat_pct = moments_status[cols]
    
    fig, ax = plt.subplots(figsize=(12, 8))

    # Création de la heatmap
    sns.heatmap(mom_stat_pct, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={'label': 'Percentage (%)'}, linewidths=0.5, ax=ax)
    
    # Titre et labels
    plt.title("Distribution of listening moments by professional status", fontsize=16, pad=20)
    plt.xlabel("Listening Moment", fontsize=13)
    plt.ylabel("Professional Status", fontsize=13)

    # Ajustements finaux
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    # Sauvegarde du graphique
    plt.savefig("./moments_ecoute_par_statut.png", dpi=200)
    plt.close()
    
    print("Graphique généré : ./moments_ecoute_par_statut.png")

