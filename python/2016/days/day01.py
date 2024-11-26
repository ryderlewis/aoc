from .day import Day


class Day01(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        dirs = ((-1, 0), (0, 1), (1, 0), (0, -1))
        cdir = 0
        r, c = 0, 0
        for inst in self.instructions():
            if inst[0] == 'R':
                cdir = (cdir + 1) % len(dirs)
            elif inst[0] == 'L':
                cdir = (cdir - 1) % len(dirs)
            r += dirs[cdir][0] * inst[1]
            c += dirs[cdir][1] * inst[1]
        return str(abs(r) + abs(c))

    def part2(self) -> str:
        dirs = ((-1, 0), (0, 1), (1, 0), (0, -1))
        cdir = 0
        r, c = 0, 0
        vis = {(0, 0)}
        for inst in self.instructions():
            if inst[0] == 'R':
                cdir = (cdir + 1) % len(dirs)
            elif inst[0] == 'L':
                cdir = (cdir - 1) % len(dirs)
            next_r = r + dirs[cdir][0] * inst[1]
            next_c = c + dirs[cdir][1] * inst[1]

            if r != next_r:
                start_r, end_r = r, next_r
                diff = 1
                if start_r > end_r:
                    diff = -1
                r = start_r
                while r != end_r:
                    r += diff
                    if (r, c) in vis:
                        return str(abs(r) + abs(c))
                    vis.add((r, c))
            else:
                start_c, end_c = c, next_c
                diff = 1
                if start_c > end_c:
                    diff = -1
                c = start_c
                while c != end_c:
                    c += diff
                    if (r, c) in vis:
                        return str(abs(r) + abs(c))
                    vis.add((r, c))
        return ""

    def instructions(self) -> tuple[tuple[str, int], ...]:
        return tuple((token[:1], int(token[1:])) for token in self.data_lines()[0].split(', '))