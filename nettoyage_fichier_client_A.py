import pandas as pd
import os
from datetime import datetime

# Chemin relatif : les fichiers CSV sont attendus dans le dossier data/ a cote du script
chemin_base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
fichier_csv = os.path.join(chemin_base, 'fichierClient.csv')
fichier_final = os.path.join(chemin_base, 'fichierClient_cleaned.csv')
fichier_log = os.path.join(chemin_base, 'log_modifications.txt')

# Fonction pour le log (Exercice 7 du TP)
def ecrire_log(texte):
    # j'ai cherché comment mettre l'heure actuelle
    temps = datetime.now().strftime("%H:%M:%S")
    message = f"[{temps}] {texte}"
    print(message) 
    # j'ouvre en mode 'a' pour ajouter à la suite
    with open(fichier_log, "a", encoding="utf-8") as f:
        f.write(message + "\n")

# On efface l'ancien log s'il existe
if os.path.exists(fichier_log):
    os.remove(fichier_log)

ecrire_log("Début du script de nettoyage")

try:
    # Chargement du fichier (Exercice 1)
    # j'utilise sep=None pour que pandas trouve tout seul si c'est , ou ;
    df = pd.read_csv(fichier_csv, sep=None, engine='python', encoding='utf-8')
    ecrire_log(f"Fichier chargé avec {len(df)} lignes")

    # --- Nettoyage des données (Exercice 4) ---

    # Ordre des colonnes (pour les données inversées)
    colonnes_ok = [
        'ID', 'Year_Birth', 'Education', 'Marital_Status', 'Kidhome', 'Teenhome', 
        'Income', 'Dt_Customer', 'Recency', 'MntFruits', 'MntMeatProducts', 
        'MntWines', 'MntFishProducts', 'MntSweetProducts', 'MntGoldProds', 
        'NumDealsPurchases', 'NumWebPurchases', 'NumCatalogPurchases', 
        'NumStorePurchases', 'NumWebVisitsMonth'
    ]
    df = df[colonnes_ok]
    ecrire_log("Colonnes remises dans le bon ordre")

    # Valeurs manquantes (Exercice 4.2)
    # Pour le revenu on utilise la médiane
    # df['Income'] = df['Income'].fillna(0) # non ça marche pas bien pour les stats
    val_mediane = df['Income'].median()
    df['Income'] = df['Income'].fillna(val_mediane)
    ecrire_log(f"Revenus manquants remplacés par la médiane : {val_mediane}")

    # Pour Education et Marital_Status on utilise le mode
    # je fais pareil pour les deux colonnes (boucle for)
    for col in ['Education', 'Marital_Status']:
        le_mode = df[col].mode()[0]
        df[col] = df[col].fillna(le_mode)
        ecrire_log(f"Valeurs vides dans {col} remplacées par le mode : {le_mode}")

    # Correction des typos (Exercice 4.1)
    # Education
    df['Education'] = df['Education'].str.strip().replace({'2n Cycle': '2nd Cycle'})
    
    # Statuts matrimoniaux (on met la 1ère lettre en majuscule et on enlève les espaces)
    df['Marital_Status'] = df['Marital_Status'].str.strip().str.capitalize()
    
    # regroupement des statuts bizarres
    mapping = {'Alone': 'Single', 'Yolo': 'Single', 'Absurd': 'Single'}
    df['Marital_Status'] = df['Marital_Status'].replace(mapping)
    ecrire_log("Correction des typos dans Education et Marital_Status terminée")

    # Dates mal rentrées
    df['Dt_propre'] = pd.to_datetime(df['Dt_Customer'], errors='coerce')
    nb_bad = df['Dt_propre'].isnull().sum()
    df = df.dropna(subset=['Dt_propre'])
    df['Dt_Customer'] = df['Dt_propre']
    df = df.drop(columns=['Dt_propre'])
    ecrire_log(f"Suppression de {nb_bad} lignes avec des dates invalides")


    # --- Ajout des colonnes (Exercice 5) ---

    # Taille du foyer
    # On regarde si la personne est en couple (Married ou Together)
    en_couple = df['Marital_Status'].isin(['Married', 'Together']).astype(int)
    df['Foyer_Size'] = 1 + en_couple + df['Kidhome'] + df['Teenhome']

    # Revenu par personne
    df['Avg_Income_Per_Person'] = df['Income'] / df['Foyer_Size']

    # Totaux
    list_depenses = ['MntWines', 'MntFruits', 'MntMeatProducts', 'MntFishProducts', 'MntSweetProducts', 'MntGoldProds']
    list_achats = ['NumWebPurchases', 'NumCatalogPurchases', 'NumStorePurchases']
    
    df['Total_Mnt'] = df[list_depenses].sum(axis=1)
    df['Total_Purchases'] = df[list_achats].sum(axis=1)

    # Moyenne par commande (ça marche mieux comme ça pour éviter les erreurs)
    df['Avg_Mnt_Per_Purchase'] = df['Total_Mnt'] / df['Total_Purchases']
    df['Avg_Mnt_Per_Purchase'] = df['Avg_Mnt_Per_Purchase'].fillna(0)

    # Moyenne par personne
    df['Avg_Mnt_Per_Person'] = df['Total_Mnt'] / df['Foyer_Size']
    
    ecrire_log("Calcul des nouvelles colonnes fini")


    # --- Finition et Sauvegarde ---

    # Suppression des doublons (Exercice 6)
    count_avant = len(df)
    df = df.drop_duplicates(subset=['ID'], keep='first')
    count_apres = len(df)
    ecrire_log(f"Suppression de {count_avant - count_apres} doublons")

    print(f"Nombre de lignes finales : {len(df)}")

    # Enregistrement (Exercice 1)
    df.to_csv(fichier_final, index=False, encoding='utf-8')
    ecrire_log(f"Fichier sauvegardé sous le nom : {os.path.basename(fichier_final)}")

except Exception as e:
    ecrire_log(f"Erreur pendant le script : {e}")

ecrire_log("Fin du script")