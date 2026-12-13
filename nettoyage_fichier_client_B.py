import pandas as pd
import os
from datetime import datetime

# Chemin relatif : les fichiers CSV sont attendus dans le dossier data/ a cote du script
chemin_base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
fichier_csv = os.path.join(chemin_base, 'fichierClientB.csv')
fichier_final = os.path.join(chemin_base, 'fichierClientB_cleaned.csv')
fichier_log = os.path.join(chemin_base, 'log_modifications_B.txt')

# Fonction pour écrire dans le log (Exercice 7)
def ecrire_log(texte):
    temps = datetime.now().strftime("%H:%M:%S")
    message = f"[{temps}] {texte}"
    print(message)
    with open(fichier_log, "a", encoding="utf-8") as f:
        f.write(message + "\n")

# Suppression de l'ancien log s'il existe
if os.path.exists(fichier_log):
    os.remove(fichier_log)

ecrire_log("Début du script de nettoyage du fichier B")

try:
    # Chargement du fichier
    df = pd.read_csv(fichier_csv, sep=None, engine='python', encoding='utf-8')
    ecrire_log(f"Fichier chargé avec {len(df)} lignes")

    # --- Nettoyage des données (Exercice 4) ---

    # Remise des colonnes dans le bon ordre (données inversées)
    colonnes_ok = [
        'ID', 'Year_Birth', 'Education', 'Marital_Status', 'Kidhome', 'Teenhome',
        'Income', 'Dt_Customer', 'Recency',
        'MntFruits', 'MntMeatProducts', 'MntWines',
        'MntFishProducts', 'MntSweetProducts', 'MntGoldProds',
        'NumDealsPurchases', 'NumWebPurchases',
        'NumCatalogPurchases', 'NumStorePurchases', 'NumWebVisitsMonth'
    ]

    df = df[colonnes_ok]
    ecrire_log("Colonnes remises dans le bon ordre")

    # Valeurs manquantes
    # Income → médiane
    mediane_income = df['Income'].median()
    df['Income'] = df['Income'].fillna(mediane_income)
    ecrire_log(f"Revenus manquants remplacés par la médiane : {mediane_income}")

    # Education et Marital_Status → mode
    for col in ['Education', 'Marital_Status']:
        mode_col = df[col].mode()[0]
        df[col] = df[col].fillna(mode_col)
        ecrire_log(f"Valeurs manquantes dans {col} remplacées par le mode : {mode_col}")

    # Correction des formats
    df['Education'] = df['Education'].str.strip().replace({'2n Cycle': '2nd Cycle'})

    df['Marital_Status'] = df['Marital_Status'].str.strip().str.capitalize()
    df['Marital_Status'] = df['Marital_Status'].replace({
        'Alone': 'Single',
        'Yolo': 'Single',
        'Absurd': 'Single'
    })
    ecrire_log("Correction des typos terminée")

    # Dates mal formatées
    df['Dt_propre'] = pd.to_datetime(df['Dt_Customer'], errors='coerce')
    nb_dates_invalides = df['Dt_propre'].isnull().sum()
    df = df.dropna(subset=['Dt_propre'])
    df['Dt_Customer'] = df['Dt_propre']
    df = df.drop(columns=['Dt_propre'])
    ecrire_log(f"Suppression de {nb_dates_invalides} lignes avec dates invalides")

    # --- Ajout des colonnes (Exercice 5) ---

    # Taille du foyer
    en_couple = df['Marital_Status'].isin(['Married', 'Together']).astype(int)
    df['Foyer_Size'] = 1 + en_couple + df['Kidhome'] + df['Teenhome']

    # Revenu moyen par personne
    df['Avg_Income_Per_Person'] = df['Income'] / df['Foyer_Size']

    # Dépenses et commandes
    depenses = [
        'MntWines', 'MntFruits', 'MntMeatProducts',
        'MntFishProducts', 'MntSweetProducts', 'MntGoldProds'
    ]
    commandes = ['NumWebPurchases', 'NumCatalogPurchases', 'NumStorePurchases']

    df['Total_Mnt'] = df[depenses].sum(axis=1)
    df['Total_Purchases'] = df[commandes].sum(axis=1)

    # Dépense moyenne par commande
    df['Avg_Mnt_Per_Purchase'] = df['Total_Mnt'] / df['Total_Purchases']
    df['Avg_Mnt_Per_Purchase'] = df['Avg_Mnt_Per_Purchase'].fillna(0)

    # Dépense moyenne par personne
    df['Avg_Mnt_Per_Person'] = df['Total_Mnt'] / df['Foyer_Size']

    ecrire_log("Ajout des nouvelles colonnes terminé")

    # --- Sauvegarde ---
    df.to_csv(fichier_final, index=False, encoding='utf-8')
    ecrire_log(f"Fichier nettoyé sauvegardé sous : {os.path.basename(fichier_final)}")

except Exception as e:
    ecrire_log(f"Erreur pendant le script : {e}")

ecrire_log("Fin du script de nettoyage du fichier B")
