import sys

def main():

    current_url = None
    current_count = 0

    for line in sys.stdin:
        parts = line.strip().split("\t")

        if len(parts) != 2:
            continue

        url, value = parts

        try:
            count = int(value)
        except ValueError:
            continue

        if current_url is None:
            current_url = url
            current_count = count

        elif url == current_url:
            current_count += count

        else:
            print(f"{current_url}\t{current_count}")

            current_url = url
            current_count = count

    if current_url is not None:
        print(f"{current_url}\t{current_count}")


if __name__ == "__main__":
    main()