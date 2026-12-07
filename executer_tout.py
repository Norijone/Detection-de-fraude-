"""Projet 5 · Détection de fraude bancaire — exécute toute la chaîne de traitement.

Ordre : phase 2 (2.1 à 2.6) → phase 2 (2.7 à 2.10) → phase 3 (3.1 à 3.7) → tableau de bord.

Utilisation (depuis ce dossier) :
    python executer_tout.py              # tout exécuter
    python executer_tout.py --depuis 2.7 # reprendre à la tâche 2.7
    python executer_tout.py --depuis 3   # phase 3 seulement (la table consolidée doit exister)
    python executer_tout.py --tableau    # reconstruire seulement le tableau de bord
"""
import argparse, subprocess, sys, time, zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ETAPES = [
    ("2.1", "Phase 2 · 2.1 à 2.6 · diagnostic", "Projet5_Phase2_taches_2.1_a_2.6.ipynb"),
    ("2.7", "Phase 2 · 2.7 à 2.10 · nettoyage, fusion, score", "Projet5_Phase2_taches_2.7_a_2.10.ipynb"),
    ("3", "Phase 3 · 3.1 à 3.7 · analyse exploratoire", "Projet5_Phase3_analyse_exploratoire.ipynb"),
]
DONNEES = ICI / "data" / "donnees banque"
FICHIERS = ["users_data.csv", "cards_data.csv", "transactions_data.csv", "mcc_codes.json", "fraud_labels.json"]
TABLE = ICI / "data" / "interim" / "table_consolidee.parquet"
NOYAU = "projet5-fraude"


def verifier_python():
    if sys.version_info < (3, 11):
        sys.exit(f"Python {sys.version.split()[0]} détecté : il faut Python 3.11 ou plus récent.")


def preparer_donnees():
    if all((DONNEES / f).exists() for f in FICHIERS):
        return
    archive = ICI / "data" / "donnees_banque.zip"
    if archive.exists():
        print("Décompression de data/donnees_banque.zip (1,4 Go, environ 1 minute)…")
        with zipfile.ZipFile(archive) as z:
            z.extractall(ICI / "data")
    manquants = [f for f in FICHIERS if not (DONNEES / f).exists()]
    if manquants:
        sys.exit("Données introuvables. Copie donnees_banque.zip dans le dossier data/ puis relance.\n"
                 f"Fichiers attendus dans « data/donnees banque/ » : {', '.join(FICHIERS)}")


def installer_noyau():
    # Noyau Jupyter dédié qui pointe vers ce Python (évite d'utiliser un autre Python installé sur l'ordinateur)
    subprocess.run([sys.executable, "-m", "ipykernel", "install", "--sys-prefix", "--name", NOYAU,
                    "--display-name", "Python (Projet 5)"], check=True, capture_output=True)


def executer_notebook(fichier):
    import nbformat
    from nbclient import NotebookClient
    chemin = ICI / fichier
    nb = nbformat.read(chemin, as_version=4)
    meta = dict(nb.metadata.get("kernelspec", {}))
    client = NotebookClient(nb, kernel_name=NOYAU, timeout=None, resources={"metadata": {"path": str(ICI)}})
    try:
        client.execute()
    finally:
        if meta:
            nb.metadata["kernelspec"] = meta
        nbformat.write(nb, chemin)   # le notebook est enregistré avec ses nouveaux résultats, même en cas d'erreur


def construire_tableau():
    subprocess.run([sys.executable, str(ICI / "outils" / "construire_tableau_de_bord.py")], check=True)
    print("  → sorties/tableau_de_bord_fraude.html")


def main():
    p = argparse.ArgumentParser(description="Projet 5 · exécution de toutes les phases")
    p.add_argument("--depuis", choices=[e[0] for e in ETAPES], default="2.1", help="étape de départ")
    p.add_argument("--tableau", action="store_true", help="reconstruire seulement le tableau de bord")
    a = p.parse_args()
    verifier_python()
    if a.tableau:
        construire_tableau(); return
    preparer_donnees()
    depart = [e[0] for e in ETAPES].index(a.depuis)
    if depart == 2 and not TABLE.exists():
        sys.exit("La table consolidée n'existe pas encore : lance d'abord l'étape 2.7 (--depuis 2.7).")
    installer_noyau()
    (ICI / "sorties" / "figures").mkdir(parents=True, exist_ok=True)
    debut = time.time()
    for code, titre, fichier in ETAPES[depart:]:
        print(f"\n▶ {titre}  ({fichier})", flush=True)
        t = time.time()
        try:
            executer_notebook(fichier)
        except Exception as e:
            print(f"\n✖ Erreur pendant {fichier} :\n{str(e)[-2500:]}")
            print("Le notebook a été enregistré jusqu'à la cellule en erreur : ouvre-le pour voir le détail.")
            sys.exit(1)
        print(f"  ✔ terminé en {time.time() - t:.0f} s", flush=True)
    print("\n▶ Tableau de bord")
    construire_tableau()
    print(f"\nTout est terminé en {(time.time() - debut) / 60:.1f} min. Résultats dans le dossier « sorties ».")


if __name__ == "__main__":
    main()
