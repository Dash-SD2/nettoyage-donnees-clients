# 🧹 Nettoyage et préparation de données clients

> Partir de deux fichiers clients bruts et incohérents, et obtenir **un jeu de données propre, enrichi et fusionné**, avec **une trace de chaque décision** prise en chemin.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas)
![Projet](https://img.shields.io/badge/SAE-BUT%20SD-informational)

SAE du BUT Science des Données, IUT Clermont Auvergne, site d'Aurillac, 2025-2026.

---

## 🎯 Contexte

Une enseigne de supermarché américaine fournit deux fichiers clients (`fichierClientA` et `fichierClientB`). Ils contiennent des valeurs manquantes, des fautes de frappe, des dates invalides, des colonnes inversées et des doublons. L'objectif était de les rendre **exploitables pour une analyse statistique**.

Le projet était prévu en binôme. **Je l'ai finalement réalisé entièrement seul.**

## 💡 Ce que fait le code

| Étape | Traitement | Choix et justification |
|---|---|---|
| 1. Chargement | Lecture CSV avec pandas | — |
| 2. Valeurs manquantes | Revenus remplacés par la **médiane** | Plus robuste que la moyenne face aux valeurs extrêmes |
| | Variables catégorielles (Education, Marital_Status) remplacées par le **mode** | Préserve la modalité dominante |
| 3. Incohérences | Statuts « Yolo », « Absurd » et « Alone » regroupés en « Single » | Modalités absurdes ou synonymes |
| | Dates non corrigeables détectées puis supprimées | Évite de propager des erreurs |
| 4. Enrichissement | Taille du foyer, revenu par personne, dépenses totales, panier moyen | Variables directement utiles à l'analyse |
| 5. Doublons | Suppression des doublons par ID (script A) | Évite de compter deux fois un même client |
| 6. Export | Un fichier nettoyé par source (`*_cleaned.csv`) | Les deux fichiers suivent les mêmes règles de nettoyage, la fusion reste à faire |
| 7. Traçabilité | **Journal horodaté** de chaque opération | Chaque modification est compréhensible même sans connaître le projet |

## 📂 Fichiers

```
nettoyage-donnees-clients/
├── nettoyage_fichier_client_A.py
├── nettoyage_fichier_client_B.py
├── data/                  # fichierClient.csv et fichierClientB.csv (non versionnés)
└── README.md
```

## ▶️ Lancer

```bash
pip install pandas
python nettoyage_fichier_client_A.py
python nettoyage_fichier_client_B.py
```

## 🔁 Ce que j'en retiens

- **Une décision de nettoyage doit pouvoir se justifier**, que ce soit dans le code, dans le journal ou dans le rapport.
- **Rester rigoureux sans personne pour valider ses choix**, puisque j'ai mené seul un projet prévu à deux.
- **À améliorer** : regrouper le nettoyage dans **une seule fonction réutilisable** pour les deux fichiers, au lieu de deux scripts proches, et ajouter des statistiques avant/après (distribution des revenus, part de lignes supprimées).

---

👤 **Jean-Cédric Lallé** · Étudiant en BUT Science des Données · [LinkedIn](https://www.linkedin.com/in/jeancedricclement)
