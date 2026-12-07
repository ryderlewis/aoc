from .day import Day
from dataclasses import dataclass
from collections import namedtuple


Point = namedtuple('Point', ('row', 'col'))


@dataclass(frozen=True)
class Forest:
    cols: int
    rows: int
    points: set[Point]


class Day03(Day):
    def part1(self):
        return self._solve(rotate=False)

    def part2(self):
        return self._solve(rotate=True)

    def _solve(self, rotate: bool) -> int:
        f = self._parse()
        squares = set()

        for col in range(f.cols - 1):
            for row in range(f.rows - 1):
                max_width = min(f.rows - row, f.cols - col)
                max_offset = max_width - 1 if rotate else 1
                for width in range(1, max_width):
                    for offset in range(max_offset):
                        ul = Point(row=row, col=col + offset)
                        ur = Point(row=row + offset, col=col + width)
                        lr = Point(row=row + width, col=col + width - offset)
                        ll = Point(row=row + width - offset, col=col)

                        attempt = tuple(sorted([ul, ur, lr, ll]))
                        if all(p in f.points for p in attempt):
                            squares.add(attempt)

        return len(squares)

    def _parse(self) -> Forest:
        lines = self.data_lines()
        f = Forest(cols=len(lines[0]), rows=len(lines), points=set())

        for row in range(f.rows):
            for col in range(f.cols):
                if lines[row][col] == '#':
                    f.points.add(Point(row=row, col=col))

        return f