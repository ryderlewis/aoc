from .day import Day

class Day03(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        s = {(0,0)}
        p = (0,0)
        for c in self.data_lines()[0].strip():
            if c == '<':
                p = (p[0]-1, p[1])
            elif c == '>':
                p = (p[0]+1, p[1])
            elif c == 'v':
                p = (p[0], p[1]+1)
            elif c == '^':
                p = (p[0], p[1]-1)
            s.add(p)
        return str(len(s))


    def part2(self) -> str:
        s = {(0,0)}
        p = (0,0)
        r = (0,0)
        for c in self.data_lines()[0].strip():
            p, r = r, p
            if c == '<':
                p = (p[0]-1, p[1])
            elif c == '>':
                p = (p[0]+1, p[1])
            elif c == 'v':
                p = (p[0], p[1]+1)
            elif c == '^':
                p = (p[0], p[1]-1)
            s.add(p)
        return str(len(s))
