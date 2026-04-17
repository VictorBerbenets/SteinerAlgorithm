#!/usr/bin/env python3
import sys
import os
from steiner import SteinerSolver

def print_usage():
    print("Usage:")
    print("  python main.py <test_name>.json          # basic algorithm")
    print("  python main.py -m <test_name>.json       # modified algorithm")

def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    use_modified = False
    input_file = ""

    if sys.argv[1] == "-m":
        if len(sys.argv) < 3:
            print_usage()
            sys.exit(1)
        use_modified = True
        input_file = sys.argv[2]
    else:
        input_file = sys.argv[1]

    base, _ = os.path.splitext(input_file)
    output_file = base + "_out.json"

    try:
        solver = SteinerSolver()
        solver.load_from_json(input_file)
        if use_modified:
            solver.solve_modified()
        else:
            solver.solve()
        solver.save_to_json(output_file)
        print(f"Result saved to {output_file}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
