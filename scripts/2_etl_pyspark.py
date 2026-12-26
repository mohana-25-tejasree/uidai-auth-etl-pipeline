from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, to_date
from sqlalchemy import create_engine

print("1. Starting Spark Session...")
spark = SparkSession.builder \
    .appName("UIDAI_Auth_ETL") \
    .config("spark.driver.memory", "4g") \
    .getOrCreate()

# Reduce noisy Spark logs in terminal
spark.sparkContext.setLogLevel("ERROR")

print("2. Extracting raw CSV data...")
raw_df = spark.read.csv("data/raw_auth_logs.csv", header=True, inferSchema=True)
print(f"   Raw row count: {raw_df.count()}")

print("3. Transforming & cleaning data...")
clean_df = raw_df \
    .dropDuplicates(["transaction_id"]) \
    .fillna({"device_id": "UNKNOWN_DEVICE", "error_code": "NONE"}) \
    .withColumn("auth_timestamp", to_timestamp(col("timestamp"))) \
    .withColumn("auth_date", to_date(col("auth_timestamp"))) \
    .drop("timestamp")

print(f"   Cleaned row count (duplicates removed): {clean_df.count()}")

print("4. Writing partitioned Parquet files (Big Data storage)...")
clean_df.write.mode("overwrite").partitionBy("state", "auth_date").parquet("data/processed_parquet/")

print("5. Loading clean records into MySQL data warehouse...")
pandas_df = clean_df.withColumnRenamed("state", "state_name").toPandas()

# REPLACE 'YOUR_MYSQL_PASSWORD' WITH YOUR ACTUAL MYSQL ROOT PASSWORD BELOW
engine = create_engine('mysql+mysqlconnector://root:2s3k4m5s@localhost:3306/uidai_warehouse')

pandas_df.to_sql('fact_auth_logs', engine, if_exists='append', index=False, chunksize=50000)

print("Success! All 1,000,000 clean records loaded into MySQL.")
spark.stop()
