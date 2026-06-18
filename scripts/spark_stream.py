from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_timestamp
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

# Initialize Spark Session configured for HDFS and YARN integration
spark = SparkSession.builder \
    .appName("OpenAQ-Streaming-Pipeline") \
    .config("spark.sql.parquet.compression.codec", "snappy") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Schema for the incoming JSON data from Kafka
schema = StructType([
    StructField("timestamp", StringType()),
    StructField("value", DoubleType()),
    StructField("lat", DoubleType()),
    StructField("lon", DoubleType()),
    StructField("sensorsId", StringType()),
    StructField("parameter", StringType()),
    StructField("unit", StringType())
])

# Read stream from Kafka
kafka_df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "openaq-stream") \
    .option("startingOffsets", "latest") \
    .load()

# Parse the value column from Kafka as JSON
parsed_df = kafka_df.selectExpr("CAST(value AS STRING) as json_payload") \
    .select(from_json(col("json_payload"), schema).alias("data")) \
    .select("data.*")

# Add a timestamp field for watermarking and event-time based deduplication
timestamped_df = parsed_df.withColumn(
    "event_time", 
    to_timestamp(col("timestamp"), "yyyy-MM-dd HH:mm:ss")
)

# Deduplicate based on timestamp and sensorsId using watermark (10 minutes buffer)
dedup_df = timestamped_df \
    .withWatermark("event_time", "10 minutes") \
    .dropDuplicates(["timestamp", "sensorsId"])

# Write the processed streaming data to HDFS in Parquet format
query = dedup_df.writeStream \
    .format("parquet") \
    .option("path", "hdfs://localhost:9000/openaq/parquet") \
    .option("checkpointLocation", "hdfs://localhost:9000/openaq/checkpoint") \
    .outputMode("append") \
    .start()

print("Spark Streaming Job started. Writing processed Parquet data to HDFS...")
query.awaitTermination()
