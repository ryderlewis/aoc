from .day import Day


class Day20(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def condensed(blocked: list[tuple[int, int]]) -> list[tuple[int, int]]:
        blocked = sorted(blocked)
        ret = []
        while blocked:
            (l, r) = blocked.pop(0)
            condense = True
            while condense:
                condense = False
                for i, (bl, br) in enumerate(blocked):
                    if bl <= r + 1:
                        l, r = l, max(r, br)
                        blocked.pop(i)
                        condense = True
                        break
            ret.append((l, r))
        return ret

    def part1(self) -> str:
        blocked = sorted(self.parse())
        condensed = self.condensed(blocked)
        return str(condensed[0][1]+1)

    def part2(self) -> str:
        blocked = sorted(self.parse())
        condensed = self.condensed(blocked)
        possible = 2**32
        for (l, r) in condensed:
            possible -= (r+1-l)
        return str(possible)

    def parse(self) -> list[tuple[int, int]]:
        ret = []
        for line in self.data_lines():
            l, r = map(int, line.split('-'))
            ret.append((l, r))
        return ret
