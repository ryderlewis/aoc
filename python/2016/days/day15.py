from .day import Day
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Disc:
    positions: int
    start_position: int

    def position_at_time(self, time: int) -> int:
        return (self.start_position + time) % self.positions

    def start_at(self, depth: int) -> tuple[int, int]:
        # this disc is passable when its position at the time
        # the ball passes is at 0.
        pos_at_depth = (self.start_position + depth) % self.positions
        return (self.positions - pos_at_depth) % self.positions, self.positions

class Day15(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def find_time(discs: list[Disc]) -> int:
        depths = [d.start_at(i) for i, d in enumerate(discs, 1)]
        t = 0
        while True:
            if all(t % d[1] == d[0] for d in depths):
                return t
            t += 1

    def part1(self) -> str:
        discs = self.parse()
        return str(self.find_time(discs))

    def part2(self) -> str:
        discs = self.parse()
        discs.append(Disc(11, 0))
        return str(self.find_time(discs))

    def parse(self) -> list[Disc]:
        discs = []
        pattern = re.compile(r'^Disc #(\d+) has (\d+) positions; at time=0, it is at position (\d+).$')
        for i, line in enumerate(self.data_lines(), 1):
            # Disc #4 has 13 positions; at time=0, it is at position 7.
            match = pattern.match(line)
            assert match is not None
            disc_num, positions, start_position = map(int, match.groups())
            assert disc_num == i
            discs.append(Disc(positions, start_position))
        return discs
