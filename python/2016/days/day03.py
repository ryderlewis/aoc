from .day import Day


class Day03(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        possible = 0
        for sides in self.parse():
            a, b, c = sorted(sides)
            if a + b > c:
                possible += 1
        return str(possible)

    def part2(self) -> str:
        possible = 0
        nums = self.parse()
        for i in range(0, len(nums), 3):
            t1 = nums[i][0], nums[i+1][0], nums[i+2][0]
            t2 = nums[i][1], nums[i+1][1], nums[i+2][1]
            t3 = nums[i][2], nums[i+1][2], nums[i+2][2]
            for t in (t1, t2, t3):
                a, b, c = sorted(t)
                if a + b > c:
                    possible += 1
        return str(possible)

    def parse(self) -> tuple[tuple[int, int, int], ...]:
        ret = []
        for line in self.data_lines():
            a, b, c = map(int, line.strip().split())
            ret.append((a, b, c))
        return tuple(ret)
