from .day import Day
from dataclasses import dataclass
from itertools import combinations
import re


@dataclass
class Node:
    x: int
    y: int
    size: int
    used: int
    avail: int
    pct: int


class Day22(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        nodes = self.parse()
        count = 0
        for a, b in combinations(nodes, 2):
            if (a.x, a.y) == (b.x, b.y):
                print(f"Same: {a=}, {b=}")
            if 0 < b.used <= a.avail:
                count += 1
            elif 0 < a.used <= b.avail:
                count += 1
        return str(count)

    def part2(self) -> str:
        return "dayXX 2"

    def parse(self) -> list[Node]:
        ret = []
        for line in self.data_lines():
            if line.startswith('root@') or line.startswith('Filesystem'):
                continue
            if m := re.match(r'/dev/grid/node-x(\d+)-y(\d+)\s+(\d+)T\s+(\d+)T\s+(\d+)T\s+(\d+)%', line):
                # x, y, size, used, avail, pct = map(int, m.groups())
                ret.append(Node(*map(int, m.groups())))
            else:
                raise RuntimeError(line)
        return ret
