#!/usr/bin/env python3
"""AoC @YEAR@: hand-written solutions live in days/."""
import argparse
from days.factory import factory

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("day", type=int, choices=range(1, 26))
    parser.add_argument("part", type=int, choices=(1, 2))
    parser.add_argument("filename")
    args = parser.parse_args()
    print(factory(day=args.day, part=args.part, filename=args.filename).run())
