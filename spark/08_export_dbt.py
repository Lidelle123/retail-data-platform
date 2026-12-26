from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://admin:admin123"
    "@localhost:5432/retail_dw"
)

requete = """
SELECT
    categorie,
    quantite_vendue,
    ca_total,
    ROUND(marge_totale::numeric, 2) AS marge_totale
FROM dbt_retail.ventes_par_categorie
"""

df = pd.read_sql(requete, engine)

destination = Path("datalake/comparaisons")

destination.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    destination / "ventes_categories_dbt.csv",
    index=False
)

print(df)