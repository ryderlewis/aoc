from .day import Day


class Day01(Day):
    def part1(self):
        nums = self._parse()
        counts = {}
        for n in nums:
            if n in counts:
                counts[n] += 1
            else:
                counts[n] = 1
        x = sorted(counts.values(), reverse=True)
        i = list({n for n in nums if counts[n] in x[:3]})
        return i[0] * i[1] * i[2]

    def part2(self):
        nums = self._parse()
        counts = {}
        for n in nums:
            if n in counts:
                counts[n] += 1
            else:
                counts[n] = 1
        x = sorted(counts.values(), reverse=False)
        i = list({n for n in nums if counts[n] in x[:3]})
        return i[0] * i[1] * i[2]

    def _parse(self) -> list[int]:
        return [int(x) for x in self.data_lines()]