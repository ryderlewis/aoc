from .day import Day
from hashlib import md5


class Day05(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        s = self.data_lines()[0]
        i = 0
        output = []
        while len(output) < 8:
            m = md5(f"{s}{i}".encode()).hexdigest()
            if m.startswith('00000'):
                output.append(m[5])
            i += 1
        return ''.join(output)

    def part2(self) -> str:
        s = self.data_lines()[0]
        i = 0
        output = {}
        while len(output) < 8:
            m = md5(f"{s}{i}".encode()).hexdigest()
            if m.startswith('00000'):
                pos, val = m[5], m[6]
                if '0' <= pos <= '7':
                    pos = int(pos)
                    if pos not in output:
                        output[pos] = val
            i += 1
        return ''.join(output[i] for i in range(8))
