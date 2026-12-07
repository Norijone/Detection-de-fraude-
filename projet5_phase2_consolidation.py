"""Projet 5 – Phase 2 (tâches 2.7 à 2.10) : table consolidée pour l'analyse exploratoire.

Reconstruit la table de la phase 2 selon les décisions documentées dans la présentation
du livrable 3 : rien n'est supprimé, chaque anomalie devient un indicateur flag_*,
les variables de contexte (temps, finances, carte, comportement) sont ajoutées,
et le score « transaction suspecte » est calculé (suspecte si score >= 3).

Entrée : data/donnees banque/*.csv|json   Sortie : data/interim/table_consolidee.parquet
"""
import json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
DATA = BASE / "data" / "donnees banque"
OUT = BASE / "data" / "interim"
OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()

def montant(s):
    return pd.to_numeric(s.astype("string").str.replace("$", "", regex=False), errors="coerce").astype("float32")

# ---------- clients
u = pd.read_csv(DATA / "users_data.csv").rename(columns={"id": "client_id"})
for c in ["per_capita_income", "yearly_income", "total_debt"]:
    u[c] = montant(u[c])
u["gender"] = u["gender"].astype("category")
u["flag_revenu_douteux"] = (u.yearly_income < 1000).astype("int8")          # seuil documenté : 1 000 $
u = u.drop(columns=["address"])          # renseignement personnel (minimisation)

# ---------- cartes
c = pd.read_csv(DATA / "cards_data.csv").rename(columns={"id": "card_id"})
c["credit_limit"] = montant(c["credit_limit"])
c["expires"] = pd.to_datetime(c["expires"], format="%m/%Y")
c["acct_open_date"] = pd.to_datetime(c["acct_open_date"], format="%m/%Y")
c["has_chip"] = (c["has_chip"] == "YES").astype("int8")
for col in ["card_brand", "card_type"]:
    c[col] = c[col].astype("category")
c["flag_limite_nulle"] = (c.credit_limit == 0).astype("int8")
c = c.drop(columns=["card_number", "cvv", "card_on_dark_web", "client_id"])   # sensibles / constante / redondante

# ---------- transactions
tx = pd.read_csv(DATA / "transactions_data.csv", engine="pyarrow")
tx = tx.rename(columns={"id": "transaction_id"})
tx["amount"] = montant(tx["amount"])
z = tx["zip"]
tx["zip5"] = z.where(z.notna()).astype("Int64").astype("string").str.zfill(5).astype("category")
tx = tx.drop(columns=["zip"])
for col in ["use_chip", "merchant_city", "merchant_state"]:
    tx[col] = tx[col].astype("category")
err = tx["errors"].astype("string")
tx["errors"] = tx["errors"].fillna("Aucune").astype("category")
for col in ["transaction_id", "client_id", "card_id", "merchant_id", "mcc"]:
    tx[col] = tx[col].astype("int32")
print(f"transactions chargées : {len(tx):,} lignes ({time.time()-t0:.0f} s)")

# ---------- étiquettes et MCC
with open(DATA / "fraud_labels.json", encoding="utf-8") as f:
    lab = json.load(f)["target"]
lab = pd.Series(lab)
lab.index = lab.index.astype("int32")
fr = tx["transaction_id"].map(lab.map({"Yes": 1, "No": 0}))
tx["fraud"] = fr.astype("float32")            # NaN = non étiquetée (inconnu, pas non-fraude)
del lab, fr
with open(DATA / "mcc_codes.json", encoding="utf-8") as f:
    mcc = {int(k): v for k, v in json.load(f).items()}
tx["categorie"] = tx["mcc"].map(mcc).astype("category")

# ---------- fusion (jointures à gauche à partir des transactions)
n0 = len(tx)
tx = tx.merge(c, on="card_id", how="left", validate="many_to_one")
tx = tx.merge(u, on="client_id", how="left", validate="many_to_one")
assert len(tx) == n0
print(f"fusion : {len(tx):,} lignes ({time.time()-t0:.0f} s)")

# ---------- indicateurs d'anomalie (2.7)
tx["flag_montant_negatif"] = (tx.amount < 0).astype("int8")
tx["flag_montant_nul"] = (tx.amount == 0).astype("int8")
cols_contenu = ["date", "client_id", "card_id", "amount", "use_chip", "merchant_id", "errors"]
h = pd.util.hash_pandas_object(tx[cols_contenu], index=False)
tx["flag_doublon_contenu"] = h.duplicated(keep=False).astype("int8")
del h
fin_expiration = tx["expires"] + pd.offsets.MonthEnd(0) + pd.Timedelta(hours=23, minutes=59)
tx["flag_apres_expiration"] = (tx.date > fin_expiration).astype("int8")
tx["flag_avant_ouverture"] = (tx.date < tx.acct_open_date).astype("int8")
tx["flag_carte_autre_client"] = 0
tx["flag_carte_autre_client"] = tx["flag_carte_autre_client"].astype("int8")   # vérifié en 2.2 : 0 cas
securite = "Bad PIN|Bad CVV|Bad Card Number|Bad Expiration|Bad Zipcode"
tx["flag_erreur_securite"] = err.str.contains(securite, regex=True).fillna(False).astype("int8")
tx["flag_erreur"] = err.notna().astype("int8")
tx["flag_en_ligne"] = (tx.use_chip == "Online Transaction").astype("int8")
tx["flag_etranger"] = (tx.merchant_state.notna() & tx.zip5.isna() & (tx.flag_en_ligne == 0)).astype("int8")
del err, fin_expiration

# ---------- variables de contexte (2.9)
d = tx["date"]
tx["annee"] = d.dt.year.astype("int16")
tx["mois"] = d.dt.month.astype("int8")
tx["jour_semaine"] = d.dt.dayofweek.astype("int8")      # 0 = lundi
tx["heure"] = d.dt.hour.astype("int8")
tx["week_end"] = (tx.jour_semaine >= 5).astype("int8")
tx["nuit"] = ((tx.heure >= 22) | (tx.heure < 6)).astype("int8")
inc = tx.yearly_income.where(tx.flag_revenu_douteux == 0)
tx["ratio_dette_revenu"] = (tx.total_debt / inc).astype("float32")
tx["ratio_montant_revenu_mensuel"] = (tx.amount.abs() / (inc / 12)).astype("float32")   # montant absolu
tx["ratio_montant_limite"] = (tx.amount.abs() / tx.credit_limit.where(tx.credit_limit > 0)).astype("float32")
tx["anciennete_carte_ans"] = ((d - tx.acct_open_date).dt.days / 365.25).astype("float32")
tx["annees_depuis_pin"] = (tx.annee - tx.year_pin_last_changed).astype("int16")
del inc
tx = tx.sort_values(["card_id", "date"], kind="stable").reset_index(drop=True)
delta = tx.groupby("card_id", sort=False)["date"].diff().dt.total_seconds() / 60
tx["minutes_depuis_precedente"] = delta.astype("float32")
del delta, d
print(f"contexte : ok ({time.time()-t0:.0f} s)")

# ---------- score « transaction suspecte » (2.10) : règles fixées a priori
tx["r_rafale"] = (tx.minutes_depuis_precedente <= 1).astype("int8")
tx["r_montant_revenu"] = (tx.ratio_montant_revenu_mensuel >= 1).astype("int8")
tx["r_montant_limite"] = (tx.ratio_montant_limite >= 0.8).astype("int8")
tx["score_suspect"] = (2 * tx.flag_erreur_securite
                       + 2 * ((tx.flag_apres_expiration == 1) | (tx.flag_avant_ouverture == 1)).astype("int8")
                       + 3 * tx.flag_carte_autre_client
                       + tx.nuit + tx.flag_en_ligne + tx.r_rafale
                       + tx.r_montant_revenu + tx.r_montant_limite).astype("int8")
tx["suspecte"] = (tx.score_suspect >= 3).astype("int8")

tx.to_parquet(OUT / "table_consolidee.parquet", index=False)
print(f"table consolidée : {tx.shape[0]:,} lignes x {tx.shape[1]} colonnes ({time.time()-t0:.0f} s)")

# ---------- contrôles (à comparer avec le livrable 3)
lab_ok = tx.fraud.notna()
print("transactions étiquetées :", int(lab_ok.sum()), "| fraudes :", int(tx.fraud.sum()))
print("week-end %:", round(100 * tx.week_end.mean(), 1), "| nuit %:", round(100 * tx.nuit.mean(), 1))
print("vides ratio_dette_revenu:", int(tx.ratio_dette_revenu.isna().sum()),
      "| ratio_montant_limite:", int(tx.ratio_montant_limite.isna().sum()),
      "| minutes_depuis_precedente:", int(tx.minutes_depuis_precedente.isna().sum()))
for r in ["flag_en_ligne", "flag_erreur_securite", "r_montant_limite", "r_montant_revenu", "r_rafale", "nuit", "suspecte"]:
    m = tx[r] == 1
    print(f"{r:22s} n={int(m.sum()):>9,}  fraude%={100 * tx.loc[m & lab_ok, 'fraud'].mean():.2f}")
