import sys
import re

# Regex for extracting valid HTTP requests
REQUEST_PATTERN = re.compile(r'"[A-Z]+\s+(\S+)\s+HTTP/\d+(?:\.\d+)?"\s+\d{3}\s+(?:\d+|-)')

def main():

    for line in sys.stdin:
        match = REQUEST_PATTERN.search(line)

        if not match:
            continue

        url = match.group(1)

        print(f"{url}\t1")


if __name__ == "__main__":
    main()