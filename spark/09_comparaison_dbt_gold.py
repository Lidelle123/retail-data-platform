from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder \
    .appName("Comparaison dbt Gold") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

dbt = spark.read.csv(
    "datalake/comparaisons/ventes_categories_dbt.csv",
    header=True,
    inferSchema=True
).alias("d")

gold = spark.read.parquet(
    "datalake/gold/ventes_par_categorie"
).alias("g")

comparaison = dbt.join(
    gold,
    F.col("d.categorie") == F.col("g.categorie"),
    "full_outer"
)

resultat = comparaison.select(
    F.coalesce(
        F.col("d.categorie"),
        F.col("g.categorie")
    ).alias("categorie"),

    F.col("d.ca_total").alias("ca_dbt"),

    F.col("g.ca_total").alias("ca_gold"),

    (
        F.col("d.ca_total").cast("decimal(20,2)") -
        F.col("g.ca_total").cast("decimal(20,2)")
    ).alias("ecart_ca"),

    (
        F.col("d.quantite_vendue") -
        F.col("g.quantite_vendue")
    ).alias("ecart_quantite"),

    (
        F.col("d.marge_totale").cast("decimal(20,2)") -
        F.col("g.marge_totale").cast("decimal(20,2)")
    ).alias("ecart_marge")
)

resultat.show(truncate=False)

anomalies = resultat.filter(
    F.col("ca_dbt").isNull() |
    F.col("ca_gold").isNull() |
    F.col("ecart_ca").isNull() |
    F.col("ecart_quantite").isNull() |
    F.col("ecart_marge").isNull() |
    (F.col("ecart_ca") != 0) |
    (F.col("ecart_quantite") != 0) |
    (F.col("ecart_marge") != 0)
)

nb_anomalies = anomalies.count()

if nb_anomalies == 0:
    print("VALIDATION OK : dbt et Gold correspondent.")
else:
    print("VALIDATION ECHEC : écarts détectés.")
    anomalies.show(truncate=False)

spark.stop()

if nb_anomalies != 0:
    raise SystemExit(1)