from .day import Day
from collections import deque
from itertools import permutations


class Maze:
    def __init__(self, lines: list[str]):
        self.grid = lines
        self.nums = {}
        self.row_count = len(self.grid)
        self.col_count = len(self.grid[0])
        for row in range(self.row_count):
            for col in range(self.col_count):
                if self.grid[row][col].isnumeric():
                    self.nums[int(self.grid[row][col])] = (row, col)
        max_num = max(self.nums.keys())
        self.distances = [[0 for _ in range(max_num+1)] for _ in range(max_num+1)]
        self._populate_distances()

    def numbered_squares(self) -> list[int]:
        return sorted(self.nums.keys())

    def _populate_distances(self) -> None:
        for source_num, (r, c) in self.nums.items():
            work_items = deque([(0, r, c)])
            seen = {(r, c)}
            while work_items:
                dist, r, c = work_items.popleft()
                if self.grid[r][c].isnumeric():
                    num = int(self.grid[r][c])
                    self.distances[num][source_num] = dist
                    self.distances[source_num][num] = dist
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r+dr, c+dc
                    if (nr, nc) not in seen and self.grid[nr][nc] != '#':
                        seen.add((nr, nc))
                        work_items.append((dist+1, nr, nc))


class Day24(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        maze = Maze(self.data_lines())
        s = maze.numbered_squares()
        min_dist = 2**63  # some huge number
        for perm in permutations(s[1:]):
            num = 0
            dist = 0
            for p in perm:
                dist += maze.distances[num][p]
                num = p
            min_dist = min(min_dist, dist)
        return str(min_dist)

    def part2(self) -> str:
        maze = Maze(self.data_lines())
        s = maze.numbered_squares()
        min_dist = 2**63  # some huge number
        for perm in permutations(s[1:]):
            num = 0
            dist = 0
            for p in perm:
                dist += maze.distances[num][p]
                num = p
            dist += maze.distances[num][0]
            min_dist = min(min_dist, dist)
        return str(min_dist)
