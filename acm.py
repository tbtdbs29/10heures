# Importation des bibliothèques nécessaires
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from matplotlib.lines import Line2D


# Lecture du fichier CSV nettoyé
csv_path = "./questionnaire_cleaned.csv"
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"Fichier introuvable : {csv_path}")
x = pd.read_csv(csv_path)



# Choix des variables quantitaves/qualitatives pour l'ACM
cols_acm = ['daily_time', 'follows_latest_releases', 'discovers_artists_regularly', 'discovers_styles_regularly', 'preferred_duration', 'age_group', 'professional_status']

# Dictionnaire de noms pour la légende
display_names = {
    'daily_time': 'Daily time',
    'follows_latest_releases': 'Follows latest releases',
    'discovers_artists_regularly': 'Discovers artists regularly',
    'discovers_styles_regularly': 'Discovers styles regularly',
    'preferred_duration': 'Preferred duration',
    'age_group': 'Age group',
    'professional_status': 'Professional status'
}

# Renommer les modalités pour une meilleure lisibilité dans les graphiques

# On wrappe plt.legend pour remplacer les labels après sa création (sans toucher au reste du code)
_orig_legend = plt.legend
def _legend_with_renames(*args, **kwargs):
    leg = _orig_legend(*args, **kwargs)
    try:
        texts = leg.get_texts()
        for t, orig in zip(texts, cols_acm):
            t.set_text(display_names.get(orig, orig))
    except Exception:
        pass
    return leg

plt.legend = _legend_with_renames

# 
for col in cols_acm:
    if col in 'daily_time':
        x[col] = x[col].replace({'lte_30': 'Lower than 30m', '0.5_1e': '30m to 1h', '1_2e': '1 to 2h', '2_4e': '2 to 4h', 'gt_4': 'More than 4h'})

    if col in ('follows_latest_releases', 'discovers_artists_regularly', 'discovers_styles_regularly'):
        x[col] = x[col].replace({'0': 'No', '1': 'Yes'})

    if col in 'preferred_duration':
        x[col] = x[col].replace({'lte_90': 'Lower than 90s', '90_180e': '90 to 180s', '180_300e': '180 to 300s', 'gt_300': 'More than 300s'})

    if col in 'age_group':
        x[col] = x[col].replace({'lt_18': 'Younger than 18 years', '18_25': '18 to 25 years old', '26_35': '26 to 35 yo', '36_45': '36 to 45 yo', '46_55': '46 to 55 yo', 'gt_55': '55 years and older', 'gte_55': '55 years and older'})

    if col in 'professional_status':
        x[col] = x[col].replace({'employee': 'Employed', 'student': 'Student', 'unemployed': 'Unemployed'})

    x[col] = x[col].replace({'other': 'Other', 'no_opinion': 'No opinion', 'no_answer': 'No answer'})

df_acm = x[cols_acm].dropna()

# Encodage des variables catégorielles en variables binaires
X_dummies = pd.get_dummies(df_acm)

# Centage et réduction des variables
freq = X_dummies.mean()
X_scaled = (X_dummies - freq) / np.sqrt(freq)

# Application de l'ACP
pca = PCA(n_components=2)
coords = pca.fit_transform(X_scaled)
comps = pca.components_.T

# Facteur d'échelle pour que les variables soient lisibles par rapport aux individus
scale = np.max(np.abs(coords)) / np.max(np.abs(comps)) * 0.8
comps_scaled = comps * scale

# Création du Graphique
plt.figure(figsize=(12, 10))
sns.set_style("whitegrid")

# Nuage de points des individus (Gris discret)
plt.scatter(coords[:, 0], coords[:, 1], alpha=0.1, color='gray', label='Individuals')

# Nuage des modalités ou variables (Couleur par variable parente)
colors = plt.cm.tab10(np.linspace(0, 1, len(cols_acm)))

# Boucle pour tracer chaque modalité avec la couleur de sa variable parente
for i, col_name in enumerate(X_dummies.columns):
    x_val = comps_scaled[i, 0]
    y_val = comps_scaled[i, 1]
    
    # Retrouver la variable d'origine pour la couleur (ex: "age_group" pour "age_group_18_25")
    parent = next(c for c in cols_acm if col_name.startswith(c))
    color = colors[cols_acm.index(parent)]
    
    plt.scatter(x_val, y_val, c=[color], s=100, edgecolors='white', linewidth=1.5)
    
    # Nettoyage du label (ex: enlever "age_group_" pour ne garder que "18_25")
    label = col_name.replace(parent + '_', '')
    plt.text(x_val + 0.1, y_val + 0.1, label, color=color, fontsize=11, fontweight='bold')

# Légende

custom_lines = [Line2D([0], [0], marker='o', color='w', markerfacecolor=c, markersize=10) for c in colors]
plt.legend(custom_lines, cols_acm, title="Columns", bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=11)

# Titres et labels
plt.title("Modalities map (ACM)", fontsize=16)
plt.xlabel(f"{pca.explained_variance_ratio_[0]:.1%} inertia")
plt.ylabel(f"{pca.explained_variance_ratio_[1]:.1%} inertia")

# Axes
plt.axhline(0, color='k', linestyle=':', alpha=0.5)
plt.axvline(0, color='k', linestyle=':', alpha=0.5)

plt.tight_layout()

# Sauvegarde du graphique
plt.savefig("./acm.png", dpi=200)
plt.close()

print("Graphique généré : ./acm.png")