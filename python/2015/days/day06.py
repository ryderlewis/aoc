from .day import Day

class Instruction:
    ON = "on"
    OFF = "off"
    TOGGLE = "toggle"

    def __init__(self, line: str):
        words = line.split()
        if words[0] == "turn":
            words = words[1:]
        action, r1, _, r2 = words
        self.action = action
        self.range1 = tuple(map(int, r1.split(',')))
        self.range2 = tuple(map(int, r2.split(',')))

    def __str__(self):
        return f"Instruction({self.action}, {self.range1}, {self.range2})"


class Day06(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        instructions = self.parse()
        # the naive thing is just brute force. we can do that for now.
        grid = {(r, c): False for r in range(1000) for c in range(1000)}
        for instruction in instructions:
            start_row, end_row = instruction.range1[0], instruction.range2[0]
            start_col, end_col = instruction.range1[1], instruction.range2[1]

            for r in range(start_row, end_row+1):
                for c in range(start_col, end_col+1):
                    if instruction.action == Instruction.TOGGLE:
                        grid[(r, c)] = not grid[(r, c)]
                    elif instruction.action == Instruction.ON:
                        grid[(r, c)] = True
                    elif instruction.action == Instruction.OFF:
                        grid[(r, c)] = False
                    else:
                        raise ValueError(f"Unknown action {instruction.action}")
        return str(sum(1 for v in grid.values() if v))

    def part2(self) -> str:
        instructions = self.parse()
        # the naive thing is just brute force. we can do that for now.
        grid = {(r, c): 0 for r in range(1000) for c in range(1000)}
        for instruction in instructions:
            start_row, end_row = instruction.range1[0], instruction.range2[0]
            start_col, end_col = instruction.range1[1], instruction.range2[1]

            for r in range(start_row, end_row+1):
                for c in range(start_col, end_col+1):
                    if instruction.action == Instruction.TOGGLE:
                        grid[(r, c)] += 2
                    elif instruction.action == Instruction.ON:
                        grid[(r, c)] += 1
                    elif instruction.action == Instruction.OFF:
                        if grid[(r, c)] > 0:
                            grid[(r, c)] -= 1
                    else:
                        raise ValueError(f"Unknown action {instruction.action}")
        return str(sum(grid.values()))

    def parse(self) -> list[Instruction]:
        return [Instruction(line) for line in self.data_lines()]
