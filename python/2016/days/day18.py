from .day import Day


class Day18(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def safe_count(self, num_rows: int) -> int:
        row = [c == '^' for c in self.data_lines()[0]]
        safe_count = sum(1 for t in row if not t)
        row_count = 1
        while row_count < num_rows:
            pr = [False] + row + [False]
            row = [pr[i-1] ^ pr[i+1] for i in range(1, len(pr)-1)]
            safe_count += sum(1 for t in row if not t)
            row_count += 1
        return safe_count

    def part1(self) -> str:
        return str(self.safe_count(40))

    def part2(self) -> str:
        return str(self.safe_count(400_000))
