#!/usr/bin/env python3
import sys
import re
import gzip

def parse_args(argv):
    if len(argv) != 3:
        print("Usage: ./logstat.py <log_file> --top-resource | --top-client", file=sys.stderr)
        sys.exit(1)
    log_file = argv[1]
    mode = argv[2]
    if mode not in ("--top-resource", "--top-client"):
        print("Error: mode must be --top-resource or --top-client", file=sys.stderr)
        sys.exit(1)
    return log_file, mode

def open_log_file(filename):
    if filename.endswith('.gz'):
        return gzip.open(filename, 'rt', encoding='utf-8', errors='ignore')
    else:
        return open(filename, 'r', encoding='utf-8', errors='ignore')

def parse_log_line(line):
    pattern = re.compile(
        r'^(\S+)\s+\S+\s+\S+\s+\[[^\]]+\]\s+"(GET|POST|PUT|DELETE|HEAD|OPTIONS)\s+([^"]+)\s+HTTP/\d\.\d"\s+\d{3}\s+\d+'
    )
    match = pattern.search(line)
    if not match:
        return None
    ip = match.group(1)
    url = match.group(3)
    return {"ip": ip, "resource": url}

def top_resource(log_file):
    counter = {}
    with open_log_file(log_file) as f:
        for line in f:
            rec = parse_log_line(line)
            if rec:
                r = rec["resource"]
                counter[r] = counter.get(r, 0) + 1
    return max(counter, key=counter.get) if counter else None

def top_client(log_file):
    counter = {}
    with open_log_file(log_file) as f:
        for line in f:
            rec = parse_log_line(line)
            if rec:
                ip = rec["ip"]
                counter[ip] = counter.get(ip, 0) + 1
    return max(counter, key=counter.get) if counter else None

def main():
    log_file, mode = parse_args(sys.argv)
    try:
        if mode == "--top-resource":
            result = top_resource(log_file)
        else:
            result = top_client(log_file)

        if result is None:
            print("No valid log entries found.")
        else:
            print(result)
    except FileNotFoundError:
        print(f"Error: file '{log_file}' not found.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()