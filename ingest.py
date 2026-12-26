
import pandas as pd
from sqlalchemy import create_engine

BASE = "postgresql+psycopg2://admin:admin123@localhost:5432/"

CLES = {
    "commandes": "commande_id",
    "lignes_commandes": "ligne_id",
    "produits": "produit_id",
    "clients": "client_id",
    "magasins": "magasin_id",
}


def acquerir():
    """ACQUISITION : lire les données là où elles se trouvent."""
    oltp = create_engine(BASE + "retail_oltp")
    return {
        "commandes": pd.read_sql("SELECT * FROM commandes", oltp),
        "lignes_commandes": pd.read_sql("SELECT * FROM lignes_commandes", oltp),
        "produits": pd.read_csv("data/produits.csv"),
        "clients": pd.read_json("data/clients.json"),
        "magasins": pd.read_csv("data/magasins.csv"),
    }


def controler(sources):
    """CONTRÔLE : 'assert' arrête le programme si la condition est fausse."""

    for nom, cle in CLES.items():
        assert sources[nom][cle].notna().all(), f"{nom} : {cle} contient des vides"
        assert sources[nom][cle].is_unique, f"{nom} : {cle} contient des doublons"

    lignes = sources["lignes_commandes"]
    commandes = sources["commandes"]
    assert (lignes["quantite"] > 0).all(), "quantité nulle ou négative"
    assert (lignes[["prix_unitaire", "cout_unitaire"]] >= 0).all().all(), \
        "prix ou coût négatif"

    assert lignes["produit_id"].isin(sources["produits"]["produit_id"]).all(), \
        "une ligne de commande utilise un produit inconnu"
    assert lignes["commande_id"].isin(commandes["commande_id"]).all(), \
        "une ligne de commande utilise une commande inconnue"
    for nom, cle in [("clients", "client_id"), ("magasins", "magasin_id")]:
        assert commandes[cle].isin(sources[nom][cle]).all(), \
            f"une commande utilise un {cle} inconnu"


def ingerer(sources):
    """INGESTION : écrire les données dans staging, sans les transformer."""
    dw = create_engine(BASE + "retail_dw")
    with dw.begin() as conn:
        for nom, df in sources.items():
            df.to_sql(nom, conn, schema="staging", if_exists="replace",
                      index=False, chunksize=5000)


if __name__ == "__main__":
    sources = acquerir()

    for nom, df in sources.items():
        print(f"{nom} : {df.shape[0]} lignes, {df.shape[1]} colonnes")
        print("  Valeurs manquantes :", df.isna().sum().to_dict())
        print("  Doublons :", df.duplicated().sum())

    controler(sources)
    print("\nContrôles : OK")

    ingerer(sources)
    print("Ingestion dans staging : OK")
