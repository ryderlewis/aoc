from .day import Day
from dataclasses import dataclass

@dataclass
class Input:
    seed: str
    start: int
    length: int


class Day08(Day):
    def part1(self):
        input = self._parse()
        s = list(input.seed)
        for i in range(input.start+input.length+1):
            if len(s) > input.start + input.length + 1:
                break
            s += s[i:2*i+1][::-1]
            print(s)
        return ''.join(s[input.start-1:input.start+input.length-1])

    def part2(self):
        input = self._parse()
        return input

    def _parse(self) -> Input:
        dl = self.data_lines()
        seed = dl[0][6:]
        start = int(dl[1][16:])
        length = int(dl[2][17:])
        return Input(seed, start, length)
