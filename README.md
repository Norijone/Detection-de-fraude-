# Projet 5 – Détection de fraude bancaire

Yacine Hammadache · Kousseila Tekerrabet – La Cité, automne 2026

| Phase | Fichier | Contenu |
|---|---|---|
| 2.1 – 2.6 | `Projet5_Phase2_taches_2.1_a_2.6.ipynb` | Diagnostic : chargement, relations, formats, manquants, doublons, aberrations |
| 2.7 – 2.10 | `Projet5_Phase2_taches_2.7_a_2.10.ipynb` (ou `projet5_phase2_consolidation.py`) | Nettoyage, fusion, variables de contexte, score « suspecte » → `data/interim/table_consolidee.parquet` |
| 3.1 – 3.7 | `Projet5_Phase3_analyse_exploratoire.ipynb` | Profils clients, comportements, tests (Mann-Whitney, khi-deux, Welch, corrélations), facteurs de fraude (intervalles de Wilson, tableau croisé, régression logistique), évolution, indicateurs, visualisations |
| 3.7 | `sorties/tableau_de_bord_fraude.html` | Tableau de bord interactif (s'ouvre dans un navigateur, fonctionne hors ligne) |

Résultats : `sorties/*.xlsx` (un onglet par tâche) et `sorties/figures/*.png` (10 figures pour le rapport et les diapositives).

## Exécuter

1. Copier `donnees_banque.zip` dans `data/` (pas besoin de le décompresser).
2. Windows : double-cliquer sur `1_EXECUTER_TOUT.bat`. Il crée un environnement Python (`.venv`), installe `requirements.txt`, exécute les trois notebooks dans l'ordre et reconstruit le tableau de bord (environ 5 à 15 min, 6 Go de mémoire libre). macOS / Linux : `./executer_tout.sh`.
3. Reprendre à une étape : `python executer_tout.py --depuis 2.7`, `--depuis 3` ou `--tableau`.
4. Explorer les notebooks : `2_OUVRIR_JUPYTER.bat` (noyau « Python (Projet 5) »).

Python 3.11 ou plus récent. Le dossier `data/` n'est pas versionné (1,4 Go).
