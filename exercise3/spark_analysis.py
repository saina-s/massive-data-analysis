import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_extract, desc, asc

DEFAULT_INPUT = "hdfs://localhost:9000/user/saina/input/access.log"

# Same validation pattern used in Exercise 2
REQUEST_PATTERN = (
    r'"[A-Z]+\s+(\S+)\s+HTTP/\d+(?:\.\d+)?"\s+\d{3}\s+(?:\d+|-)'
)


def main():

    input_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT

    spark = (
        SparkSession.builder
        .appName("NASA Access Log Analysis")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        # 1. Read the log file
        logs = spark.read.text(input_path)

        # 2. Extract URLs from valid HTTP requests
        urls = logs.select(
            regexp_extract(
                col("value"),
                REQUEST_PATTERN,
                1
            ).alias("url")
        )

        # 3. Remove invalid records
        valid_urls = urls.filter(col("url") != "")

        # 4. Group URLs and count requests
        counts = valid_urls.groupBy("url").count()

        # 5. Sort by count (descending), then URL (ascending)
        top10 = (
            counts
            .orderBy(desc("count"), asc("url"))
            .limit(10)
        )

        # Display results
        print("\n========== TOP 10 MOST REQUESTED URLs ==========\n")

        top10.show(10, truncate=False)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()