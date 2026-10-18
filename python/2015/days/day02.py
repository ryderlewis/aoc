from .day import Day


class Day02(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        s = 0
        for x in self.data_lines():
            w, l, h = sorted(map(int, x.split('x')))
            s += 3*w*l + 2*w*h + 2*l*h
        return str(s)

    def part2(self) -> str:
        s = 0
        for x in self.data_lines():
            w, l, h = sorted(map(int, x.split('x')))
            s += 2*w + 2*l + w*l*h
        return str(s)
