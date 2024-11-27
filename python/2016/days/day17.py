from .day import Day
from hashlib import md5
from collections import deque

# U,D,L,R

class Day17(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.salt = self.data_lines()[0]

    def part1(self) -> str:
        pos = (0, 0)  # row, col
        target = (3, 3)  # row, col
        path = ""
        steps = 0
        work_items = deque([(steps, path, pos)])
        while work_items:
            steps, path, (row, col) = work_items.popleft()
            if (row, col) == target:
                return path
            u, d, l, r = self.available_directions(path)
            if u and row > 0:
                work_items.append((steps+1, path+'U', (row-1, col)))
            if d and row < 3:
                work_items.append((steps+1, path+'D', (row+1, col)))
            if l and col > 0:
                work_items.append((steps+1, path+'L', (row, col-1)))
            if r and col < 3:
                work_items.append((steps+1, path+'R', (row, col+1)))

    def part2(self) -> str:
        pos = (0, 0)  # row, col
        target = (3, 3)  # row, col
        path = ""
        steps = 0
        work_items = deque([(steps, path, pos)])
        longest_path = 0
        while work_items:
            steps, path, (row, col) = work_items.popleft()
            if (row, col) == target:
                longest_path = steps
                continue
            u, d, l, r = self.available_directions(path)
            if u and row > 0:
                work_items.append((steps+1, path+'U', (row-1, col)))
            if d and row < 3:
                work_items.append((steps+1, path+'D', (row+1, col)))
            if l and col > 0:
                work_items.append((steps+1, path+'L', (row, col-1)))
            if r and col < 3:
                work_items.append((steps+1, path+'R', (row, col+1)))
        return str(longest_path)

    def available_directions(self, path: str) -> tuple[bool, ...]:
        digest = md5(f"{self.salt}{path}".encode()).hexdigest()[:4]
        return tuple('b' <= c <= 'f' for c in digest)
