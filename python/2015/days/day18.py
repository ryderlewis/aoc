from .day import Day


class Grid:
    def __init__(self, lines: list[str], stuck_on: bool = False):
        row_count = len(lines)
        col_count = len(lines[0])
        cells = [False for _ in range(row_count * col_count)]
        cell_neighbors = [[] for _ in range(row_count * col_count)]
        for row, line in enumerate(lines):
            for col, char in enumerate(line):
                idx = row * col_count + col
                if char == '#':
                    cells[idx] = True
                for nr in (-1, 0, 1):
                    for nc in (-1, 0, 1):
                        if nr == 0 and nc == 0:
                            continue
                        nrow = row + nr
                        ncol = col + nc
                        nidx = nrow * col_count + ncol
                        if 0 <= nrow < row_count and 0 <= ncol < col_count:
                            cell_neighbors[idx].append(nidx)
        self.cells = cells
        self.cell_neighbors = cell_neighbors
        self.row_count = row_count
        self.col_count = col_count
        self.stuck_on = stuck_on
        self.corners = [0, col_count-1, len(cells)-col_count, len(cells)-1]
        if stuck_on:
            for idx in self.corners:
                self.cells[idx] = True

    def step(self) -> int:
        next_cells = self.cells.copy()
        count = 0
        for idx, on in enumerate(self.cells):
            if self.stuck_on and idx in self.corners:
                next_cells[idx] = True
            else:
                neighbors_on = sum(1 for i in self.cell_neighbors[idx] if self.cells[i])
                next_cells[idx] = (on and neighbors_on in [2, 3]) or (not on and neighbors_on == 3)
            if next_cells[idx]:
                count += 1
        self.cells = next_cells
        return count

    def __str__(self):
        parts = [f"Grid: {self.row_count}x{self.col_count}"]
        # parts.append(f"{self.cell_neighbors=}")
        for r in range(self.row_count):
            line = []
            for c in range(self.col_count):
                idx = r * self.col_count + c
                line.append('#' if self.cells[idx] else '.')
            parts.append(''.join(line))
        return "\n".join(parts)


class Day18(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        grid = Grid(self.data_lines())
        for _ in range(100):
            count = grid.step()
        return str(count)

    def part2(self) -> str:
        grid = Grid(self.data_lines(), True)
        for _ in range(100):
            count = grid.step()
        return str(count)
