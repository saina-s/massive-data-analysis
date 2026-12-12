import sys
import argparse
import tempfile
import heapq
from pathlib import Path
from contextlib import ExitStack


def save_batch(batch, folder, index):
    """Sort and Save batches"""
    batch.sort()
    path = folder / f"batch_{index}.txt"

    with path.open("w") as file:
        for number in batch:
            file.write(f"{number}\n")

    return path

"""
# Merge using heapq.merge()
def merge_files(input_paths, output_path):
    with ExitStack() as stack:
        files = [stack.enter_context(path.open("r")) for path in input_paths]

        with output_path.open("w") as output:
            streams = [map(int, file) for file in files]

            for number in heapq.merge(*streams):
                output.write(f"{number}\n")
"""

# Self-written merge function
def merge_files(input_paths, output_path):

    with ExitStack() as stack:
        files = [stack.enter_context(path.open("r")) for path in input_paths]
        heap = []

        # Read the first number from each file
        for file_index, file in enumerate(files):
            line = file.readline()

            if line:
                number = int(line.strip())
                heapq.heappush(heap, (number, file_index))

        # Merge the sorted files
        with output_path.open("w") as output:

            while heap:
                number, file_index = heapq.heappop(heap)
                output.write(f"{number}\n")

                # Read the next number from the same file (so we can add it to the candidates for the next position)
                line = files[file_index].readline()

                if line:
                    next_number = int(line.strip())
                    heapq.heappush(heap,(next_number, file_index))


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, required=True)
    parser.add_argument("--fan-in", type=int, required=True)
    args = parser.parse_args()

    if args.fan_in < 2:
        parser.error("--fan-in must be at least 2")

    with tempfile.TemporaryDirectory() as temp_dir:

        folder = Path(temp_dir)
        runs = []
        batch = []

        # Phase 1: Create sorted batches

        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue

            number = int(line)
            batch.append(number)

            if len(batch) == args.batch_size:
                path = save_batch(batch, folder, len(runs))
                runs.append(path)
                batch = []

        # Save the remaining numbers

        if batch:
            path = save_batch(batch, folder, len(runs))
            runs.append(path)

        # Phase 2: Merge sorted batches

        pass_number = 0

        while len(runs) > 1:
            new_runs = []

            for i in range(0, len(runs), args.fan_in):
                group = runs[i:i + args.fan_in]

                if len(group) == 1:
                    new_runs.append(group[0])
                    continue

                output_path = folder / f"merge_{pass_number}_{i}.txt"
                merge_files(group, output_path)

                for path in group:
                    path.unlink()

                new_runs.append(output_path)

            runs = new_runs
            pass_number += 1

        # Phase 3: Write final sorted output

        if runs:
            with runs[0].open("r") as file:
                for line in file:
                    sys.stdout.write(line)


if __name__ == "__main__":
    main()