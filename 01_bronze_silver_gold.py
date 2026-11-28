# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.window import Window
SOURCE_PATH="/Volumes/<catalog>/<schema>/<volume>/sample_transactions.csv"
CATALOG="<catalog>"; SCHEMA="<schema>"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
# BRONZE: append raw source and ingestion timestamp.
raw=spark.read.option("header",True).option("inferSchema",True).csv(SOURCE_PATH).withColumn("_ingested_at",F.current_timestamp())
raw.write.format("delta").mode("append").saveAsTable(f"{CATALOG}.{SCHEMA}.bronze_transactions")
# SILVER: parse, validate and deduplicate.
bronze=spark.table(f"{CATALOG}.{SCHEMA}.bronze_transactions")
silver=(bronze.withColumn("event_timestamp",F.to_timestamp("event_timestamp"))
 .withColumn("amount",F.col("amount").cast("decimal(18,2)"))
 .withColumn("transaction_id",F.trim("transaction_id"))
 .filter(F.col("transaction_id").isNotNull() & F.col("customer_id").isNotNull() & (F.col("amount")>=0)))
w=Window.partitionBy("transaction_id").orderBy(F.col("_ingested_at").desc())
silver=silver.withColumn("_rn",F.row_number().over(w)).filter(F.col("_rn")==1).drop("_rn")
silver.write.format("delta").mode("overwrite").option("overwriteSchema","true").saveAsTable(f"{CATALOG}.{SCHEMA}.silver_transactions")
# GOLD: customer-level monitoring aggregates.
clean=spark.table(f"{CATALOG}.{SCHEMA}.silver_transactions")
gold=clean.groupBy("customer_id").agg(F.count("*").alias("transaction_count"),F.sum("amount").alias("total_amount"),F.avg("amount").alias("average_amount"),F.max("amount").alias("maximum_amount"),F.countDistinct("country").alias("country_count"),F.countDistinct("device_id").alias("device_count"))
gold.write.format("delta").mode("overwrite").option("overwriteSchema","true").saveAsTable(f"{CATALOG}.{SCHEMA}.gold_customer_risk_features")
display(gold.orderBy(F.desc("total_amount")))
