from .day import Day
from collections import deque


class Day13(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fav_num = int(self.data_lines()[0])

    def part1(self) -> str:
        x, y = 1, 1
        target = (31, 39)
        seen = {(x, y)}
        work = deque([(0, x, y)])
        while work:
            steps, x, y = work.popleft()
            if (x, y) == target:
                return str(steps)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if self.is_open(nx, ny) and nx >= 0 and ny >= 0 and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    work.append((steps+1, nx, ny))

    def part2(self) -> str:
        x, y = 1, 1
        seen = {(x, y)}
        work = deque([(0, x, y)])
        while work:
            steps, x, y = work.popleft()
            if steps == 50:
                continue
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if self.is_open(nx, ny) and nx >= 0 and ny >= 0 and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    work.append((steps+1, nx, ny))
        return str(len(seen))

    def is_open(self, x: int, y: int) -> bool:
        val = self.fav_num + x*x + 3*x + 2*x*y + y + y*y
        return val.bit_count() % 2 == 0