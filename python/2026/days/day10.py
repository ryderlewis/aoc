from .day import Day
from collections import namedtuple
from dataclasses import dataclass


Coord = namedtuple('Coord', ('row', 'col'))


@dataclass
class Region:
    grid: list[str]
    rows: int
    cols: int

    @staticmethod
    def from_lines(lines: list[str]) -> Region:
        return Region(grid=[l for l in lines], rows=len(lines), cols=len(lines[0]))


class Day10(Day):
    def part1(self):
        regions = self._parse()
        for region in regions:
            print(region)
        return None

    def part2(self):
        pass

    def _parse(self) -> list[Region]:
        lines = self.data_lines()
        regions: list[Region] = []

        while lines:
            # find a blank line
            i = 0
            while i < len(lines) and len(lines[i]) > 0:
                i += 1
            regions.append(Region.from_lines(lines[:i]))
            lines = lines[i+1:]

        return regions
