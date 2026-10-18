from .day import Day


class Day01(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        data = self.data_lines()[0]
        floor = 0
        for c in data.strip():
            if c == '(':
                floor += 1
            elif c == ')':
                floor -= 1
        return f"{floor}"

    def part2(self) -> str:
        data = self.data_lines()[0]
        floor = 0
        step = 0
        for s, c in enumerate(data.strip(), 1):
            if c == '(':
                floor += 1
            elif c == ')':
                floor -= 1
                if floor < 0:
                    step = s
                    break
        return f"{step}"
