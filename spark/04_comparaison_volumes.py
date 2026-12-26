from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Comparaison Bronze Silver") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

sources = [
    "produits",
    "clients",
    "magasins",
    "commandes",
    "lignes_commandes"
]

resultats = []

for nom in sources:

    if nom == "clients":
        bronze = spark.read.json(
            "datalake/bronze/clients.json",
            multiLine=True
        )

    else:
        bronze = spark.read.csv(
            f"datalake/bronze/{nom}.csv",
            header=True,
            inferSchema=True
        )

    silver = spark.read.parquet(
        f"datalake/silver/{nom}"
    )

    nb_bronze = bronze.count()
    nb_silver = silver.count()

    resultats.append((
        nom,
        nb_bronze,
        nb_silver,
        nb_bronze - nb_silver
    ))

comparaison = spark.createDataFrame(
    resultats,
    [
        "source",
        "bronze",
        "silver",
        "lignes_supprimees"
    ]
)

comparaison.show(truncate=False)

spark.stop()