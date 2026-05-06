# Author: Joseph Francolino


import argparse
import csv
import os

VERSION = "1.0"


def parse_args():
    parser = argparse.ArgumentParser(description="Streaming CSV Deduplication Tool")

    parser.add_argument("-f", "--file", required=True, help="Input CSV file")
    parser.add_argument("--key", required=True, help="Key column(s), comma separated")
    parser.add_argument("--mode", choices=["exact"], default="exact", help="Deduplication mode")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {VERSION}")

    return parser.parse_args()


def main():
    args = parse_args()

    input_file = args.file
    keys = args.key.split(",")

    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found.")
        return

    output_file = "deduped_" + input_file
    duplicate_file = "duplicates_" + input_file

    seen = set()
    total = 0
    duplicates = 0

    with open(input_file, newline="", encoding="utf-8") as infile, \
         open(output_file, "w", newline="", encoding="utf-8") as outfile, \
         open(duplicate_file, "w", newline="", encoding="utf-8") as dupfile:

        reader = csv.DictReader(infile)

        # Validate keys exist
        for key in keys:
            if key not in reader.fieldnames:
                print(f"Error: Column '{key}' not found in CSV.")
                return

        writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
        dup_writer = csv.DictWriter(dupfile, fieldnames=reader.fieldnames)

        writer.writeheader()
        dup_writer.writeheader()

        for row in reader:
            total += 1

            key_tuple = tuple(row[k] for k in keys)

            if key_tuple in seen:
                duplicates += 1
                dup_writer.writerow(row)
            else:
                seen.add(key_tuple)
                writer.writerow(row)

    print("---- Summary ----")
    print(f"Total rows read: {total}")
    print(f"Unique rows written: {total - duplicates}")
    print(f"Duplicate rows found: {duplicates}")
    print(f"Output file: {output_file}")
    print(f"Duplicate file: {duplicate_file}")


if __name__ == "__main__":
    main()