from .day import Day

class Day04(Day):
    def part1(self):
        return sum(self._p1(x) for x in self.data_lines())

    def part2(self):
        long_ass = ''.join(self.data_lines())
        return self._p1(long_ass)

    @staticmethod
    def _p1(s: str) -> int:
        """
        counts how long of a sequence is required in order for a barcode to be printed.
        the returned value will be anywhere from [1, len(s)]
        """
        for l in range(1, len(s)):
            sub_s = [s[x:x+l] for x in range(0, len(s), l)]
            all_good = True
            for i in range(l):
                chars = {s[i] for s in sub_s if len(s) > i and s[i] != '?'}
                if len(chars) > 1:
                    all_good = False
            if all_good:
                return l

        return len(s)
