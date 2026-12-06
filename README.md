# Projet 5 – Détection de fraude bancaire

Yacine Hammadache · Kousseila Tekerrabet – La Cité, automne 2026

| Phase | Fichier | Contenu |
|---|---|---|
| 2.1 – 2.6 | `Projet5_Phase2_taches_2.1_a_2.6.ipynb` | Diagnostic : chargement, relations, formats, manquants, doublons, aberrations |
| 2.7 – 2.10 | `Projet5_Phase2_taches_2.7_a_2.10.ipynb` (ou `projet5_phase2_consolidation.py`) | Nettoyage, fusion, variables de contexte, score « suspecte » → `data/interim/table_consolidee.parquet` |
| 3.1 – 3.7 | `Projet5_Phase3_analyse_exploratoire.ipynb` | Profils clients, comportements, tests, facteurs de fraude, évolution, indicateurs, visualisations |
| 3.7 | `sorties/tableau_de_bord_fraude.html` | Tableau de bord interactif (s'ouvre dans un navigateur, fonctionne hors ligne) |

Résultats : `sorties/*.xlsx` (un onglet par tâche) et `sorties/figures/*.png` (figures pour le rapport et les diapositives).

## Exécuter

1. Décompresser `donnees_banque.zip` dans `data/` (on obtient `data/donnees banque/`).
2. `pip install pandas pyarrow matplotlib openpyxl scipy scikit-learn jupyter` (Python 3.11 à 3.13).
3. Lancer dans l'ordre : notebook 2.1–2.6, notebook 2.7–2.10 (≈ 2 min), notebook phase 3 (≈ 4 min, 5 Go de RAM libre).
4. Tableau de bord : `python outils/construire_tableau_de_bord.py sorties/tableau_de_bord_donnees.json sorties/tableau_de_bord_fraude.html chemin/vers/chart.umd.js` (Chart.js 4.4.1).

Le dossier `data/` n'est pas versionné (1,4 Go).
