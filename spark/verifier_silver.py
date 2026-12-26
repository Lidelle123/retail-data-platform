from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Verification Silver") \
    .master("local[2]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

df = spark.read.parquet(
    "datalake/silver/lignes_commandes"
)

print("Nombre de lignes :", df.count())

df.show(5)

df.printSchema()

spark.stop()