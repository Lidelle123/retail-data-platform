from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder
    .appName("Retail Gold")
    .master("local[2]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


produits = spark.read.parquet(
    "datalake/silver/produits"
)

lignes = spark.read.parquet(
    "datalake/silver/lignes_commandes"
)

commandes = spark.read.parquet(
    "datalake/silver/commandes"
)

magasins = spark.read.parquet(
    "datalake/silver/magasins"
)

# 3. CALCUL DES MESURES COMMUNES

ventes = lignes.withColumn(
    "chiffre_affaires",
    F.col("quantite") * F.col("prix_unitaire")
)

ventes = ventes.withColumn(
    "cout_total",
    F.col("quantite") * F.col("cout_unitaire")
)

ventes = ventes.withColumn(
    "marge",
    F.col("chiffre_affaires") - F.col("cout_total")
)


# ENRICHISSEMENT AVEC LES PRODUITS

ventes_produits = ventes.join(
    produits.select(
        "produit_id",
        "nom",
        "categorie"
    ),
    "produit_id",
    "inner"
)

# FONCTION : VENTES PAR CATEGORIE

def calculer_ventes_categories(df):

    return df.groupBy("categorie").agg(
        F.sum("quantite").alias("quantite_vendue"),
        F.sum("chiffre_affaires").alias("ca_total"),
        F.sum("marge").alias("marge_totale")
    )

# FONCTION : VENTES PAR PRODUIT

def calculer_ventes_produits(df):

    return df.groupBy(
        "produit_id",
        "nom",
        "categorie"
    ).agg(
        F.sum("quantite").alias("quantite_vendue"),
        F.sum("chiffre_affaires").alias("ca_total"),
        F.sum("marge").alias("marge_totale")
    )


# FONCTION : VENTES PAR MAGASIN

def calculer_ventes_magasins(df, commandes, magasins):

    df = df.join(
        commandes.select(
            "commande_id",
            "magasin_id"
        ),
        "commande_id",
        "inner"
    )

    df = df.join(
        magasins.select(
            "magasin_id",
            "nom",
            "ville",
            "region"
        ),
        "magasin_id",
        "inner"
    )

    return df.groupBy(
        "magasin_id",
        "nom",
        "ville",
        "region"
    ).agg(
        F.sum("quantite").alias("quantite_vendue"),
        F.sum("chiffre_affaires").alias("ca_total"),
        F.sum("marge").alias("marge_totale"),
        F.countDistinct("commande_id").alias(
            "nombre_commandes"
        )
    )


# FONCTION : ENREGISTREMENT DES RESULTATS

def sauvegarder_gold(df, nom):

    df.write.mode("overwrite").parquet(
        f"datalake/gold/{nom}"
    )

    print(f"Gold : {nom} - enregistrement termine")


# EXECUTION DES TRAITEMENTS

try:

    categories = calculer_ventes_categories(
        ventes_produits
    )

    par_produit = calculer_ventes_produits(
        ventes_produits
    )

    par_magasin = calculer_ventes_magasins(
        ventes,
        commandes,
        magasins
    )

    sauvegarder_gold(
        categories,
        "ventes_par_categorie"
    )

    sauvegarder_gold(
        par_produit,
        "ventes_par_produit"
    )

    sauvegarder_gold(
        par_magasin,
        "ventes_par_magasin"
    )

    print("\nVENTES PAR CATEGORIE")

    categories.createOrReplaceTempView("ventes")

    spark.sql(
        "SELECT * FROM ventes ORDER BY ca_total DESC"
    ).show(truncate=False)

    print("\nTOP 10 PRODUITS PAR CA")

    par_produit.orderBy(
        F.col("ca_total").desc()
    ).show(10, truncate=False)

    print("\nTOP 10 PRODUITS PAR QUANTITE")

    par_produit.orderBy(
        F.col("quantite_vendue").desc()
    ).show(10, truncate=False)

    print("\nVENTES PAR MAGASIN")

    par_magasin.orderBy(
        F.col("ca_total").desc()
    ).show(20, truncate=False)

finally:

    spark.stop()