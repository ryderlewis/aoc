from .day import Day
from collections import Counter


class Day06(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        for i, line in enumerate(self.data_lines()):
            if i == 0:
                counters = [Counter() for _ in range(len(line))]
            for j, c in enumerate(line):
                counters[j].update((c,))
        return ''.join([c.most_common(1)[0][0] for c in counters])

    def part2(self) -> str:
        for i, line in enumerate(self.data_lines()):
            if i == 0:
                counters = [Counter() for _ in range(len(line))]
            for j, c in enumerate(line):
                counters[j].update((c,))
        return ''.join([c.most_common(len(self.data_lines())+1)[-1][0] for c in counters])
