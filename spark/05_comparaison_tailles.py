from pathlib import Path

bronze = Path("datalake/bronze")
silver = Path("datalake/silver")

sources = [
    "produits",
    "clients",
    "magasins",
    "commandes",
    "lignes_commandes"
]

print("\nCOMPARAISON DES TAILLES BRONZE / SILVER")

separateur = "+--------------------+------------------+------------------+-------------+"

print(separateur)
print(f"| {'Source':<18} | {'Bronze (octets)':>16} | {'Silver (octets)':>16} | {'Gain (%)':>11} |")
print(separateur)

for nom in sources:

    extension = "json" if nom == "clients" else "csv"

    fichier_bronze = bronze / f"{nom}.{extension}"

    taille_bronze = fichier_bronze.stat().st_size

    taille_silver = sum(
        fichier.stat().st_size
        for fichier in (silver / nom).rglob("*.parquet")
    )

    reduction = (
        1 - taille_silver / taille_bronze
    ) * 100

    print(f"| {nom:<18} | {taille_bronze:>16} | {taille_silver:>16} | {reduction:>10.2f}% |")

print(separateur)