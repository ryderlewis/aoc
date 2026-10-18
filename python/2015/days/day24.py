from typing import Iterable
from functools import reduce

from .day import Day


def one_group(packages: list[int], weight: int) -> Iterable[tuple[list[int], list[int]]]:
    """
    packages are expected to be sorted in descending order, and all positive ints
    yields all pairs of package groups: ([the_weight], [leftover])
    """
    i = 0
    while i < len(packages) and packages[i] > weight:
        i += 1
    skip_left, to_evaluate = packages[:i], packages[i:]

    remaining = sum(to_evaluate)
    if remaining < weight:
        return
    elif remaining == weight:
        yield to_evaluate, skip_left
        return

    # if here, try both groups (with to_evaluate[0], and without it)
    # first, where to_evaluate[0] is in the matching group
    for match, remainder in one_group(to_evaluate[1:], weight-to_evaluate[0]):
        yield to_evaluate[:1] + match, skip_left + remainder

    # second, where to_evaluate[0] is not in the matching group
    for match, remainder in one_group(to_evaluate[1:], weight):
        yield match, skip_left + to_evaluate[:1] + remainder


class Day24(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        packages = sorted(self.parse(), reverse=True)
        entanglements = {}
        for g, _ in one_group(packages, sum(packages)//3):
            entanglement = reduce(lambda x, y: x*y, g, 1)
            if len(g) not in entanglements:
                entanglements[len(g)] = entanglement
            else:
                entanglements[len(g)] = min(entanglement, entanglements[len(g)])
        lens = sorted(entanglements.keys())
        return str(entanglements[lens[0]])

    def part2(self) -> str:
        packages = sorted(self.parse(), reverse=True)
        entanglements = {}
        for g, _ in one_group(packages, sum(packages)//4):
            entanglement = reduce(lambda x, y: x*y, g, 1)
            if len(g) not in entanglements:
                entanglements[len(g)] = entanglement
            else:
                entanglements[len(g)] = min(entanglement, entanglements[len(g)])
        lens = sorted(entanglements.keys())
        return str(entanglements[lens[0]])

    def parse(self) -> list[int]:
        return list(map(int, self.data_lines()))
