import time
from pyspark.sql import SparkSession


HDFS_PATH = (
    "hdfs://namenode:9000/thunderbird/"
    "Thunderbird_sample.log"
)


def extract_hostname(line):
    """
    Extract the hostname from a Thunderbird log record.

    Example:
    - 1131523501 2005.11.09 aadmin1 Nov 10 ...

    The hostname is the fourth whitespace-separated field.
    """

    fields = line.split(maxsplit=4)

    if len(fields) < 4:
        return None

    return fields[3]


def main():

    spark = (
        SparkSession.builder
        .appName("Thunderbird_Hostname_Analysis")
        .getOrCreate()
    )

    sc = spark.sparkContext

    print("\n===== THUNDERBIRD ANALYSIS =====")
    print("Input:", HDFS_PATH)

    start_time = time.perf_counter()

    # Step 1: Read the log file from HDFS
    lines = sc.textFile(HDFS_PATH)

    # Step 2: Extract hostnames
    hostnames = (
        lines.map(extract_hostname)
             .filter(lambda hostname: hostname is not None)
    )

    # Step 3: Convert each hostname to (hostname, 1)
    pairs = hostnames.map(lambda hostname: (hostname, 1))

    # Step 4: Count occurrences of each hostname
    counts = pairs.reduceByKey(
        lambda a, b: a + b,
        numPartitions=8
    )

    # Step 5: Find the 10 most frequent hostnames
    top_10 = counts.takeOrdered(
        10,
        key=lambda item: (-item[1], item[0])
    )

    elapsed = time.perf_counter() - start_time

    print("\n===== TOP 10 HOSTNAMES =====")

    for rank, (hostname, count) in enumerate(top_10, 1):
        print(f"{rank:2d}. {hostname:<30} {count:,}")

    print("\n===== EXECUTION TIME =====")
    print(f"ANALYSIS_SECONDS: {elapsed:.3f}")

    spark.stop()


if __name__ == "__main__":
    main()