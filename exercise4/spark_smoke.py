from pyspark.sql import SparkSession

# Create Spark application
spark = SparkSession.builder.appName(
    "HDFS_Docker_Smoke"
).getOrCreate()

# Read data directly from HDFS
lines = spark.sparkContext.textFile(
    "hdfs://namenode:9000/demo/urls.txt"
)

# Count occurrences of each URL
counts = (
    lines.map(str.strip)
         .filter(bool)
         .map(lambda url: (url, 1))
         .reduceByKey(lambda a, b: a + b)
         .sortBy(lambda item: (-item[1], item[0]))
         .collect()
)

# Display results
print("TEST RESULTS:", counts)

# Verify expected output
assert counts == [
    ("/home", 3),
    ("/about", 2),
    ("/contact", 1)
]

print("SMOKE TEST PASSED")

spark.stop()