from .day import Day


class Screen:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = [[0 for c in range(cols)] for r in range(rows)]

    def process_instruction(self, instruction: str) -> None:
        parts = instruction.split()
        if parts[0] == 'rect':
            cols, rows = map(int, parts[1].split('x'))
            for r in range(rows):
                for c in range(cols):
                    self.grid[r][c] = 1
        elif parts[0] == 'rotate' and parts[1] == 'row':
            row = int(parts[2].split('=')[-1])
            by = int(parts[4]) % self.cols
            self.grid[row] = self.grid[row][-by:] + self.grid[row][:-by]
        elif parts[0] == 'rotate' and parts[1] == 'column':
            col = int(parts[2].split('=')[-1])
            by = int(parts[4]) % self.rows
            orig = [self.grid[r][col] for r in range(self.rows)]
            new = orig[-by:] + orig[:-by]
            for r in range(self.rows):
                self.grid[r][col] = new[r]
        else:
            raise ValueError(f"{instruction=}")

    def on_count(self) -> int:
        return sum(sum(row) for row in self.grid)

    def __str__(self) -> str:
        lines = ["Screen("]
        for row in self.grid:
            lines.append("".join(['## ' if c else '   ' for c in row]))
        lines.append(")")
        return "\n".join(lines)



class Day08(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        screen = Screen(rows=6, cols=50)
        for line in self.data_lines():
            screen.process_instruction(line)
        return str(screen.on_count())

    def part2(self) -> str:
        screen = Screen(rows=6, cols=50)
        for line in self.data_lines():
            screen.process_instruction(line)
        return str(screen)
