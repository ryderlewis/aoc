from typing import Iterable

from .day import Day


class Day25(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        target_row, target_col = self.parse()
        for row, col, val in self.generator():
            # print(f"{row=}, {col=}, {val=}")
            if row == target_row and col == target_col:
                return str(val)

    def part2(self) -> str:
        return ""

    @staticmethod
    def generator() -> Iterable[tuple[int, int, int]]:
        """
        :return: iterator of (row, col, val)
        """
        row, col, val = 1, 1, 20151125
        while True:
            yield row, col, val
            val = (val * 252533) % 33554393
            if row == 1:
                row, col = col + 1, 1
            else:
                row, col = row - 1, col + 1

    def parse(self) -> tuple[int, int]:
        line = self.data_lines()[0].strip('.')
        parts = line.split(', column ')
        col = int(parts[1])
        return int(parts[0].split('at row ')[1]), col
