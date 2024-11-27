from .day import Day


class Day16(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def checksum(state: list[bool], length: int) -> str:
        while len(state) < length:
            state = state + [False] + [not x for x in reversed(state)]
        state = state[:length]

        checksum = [state[i] is state[i+1] for i in range(0, len(state), 2)]
        while len(checksum) % 2 == 0:
            checksum = [checksum[i] is checksum[i+1] for i in range(0, len(checksum), 2)]

        return "".join(['1' if c else '0' for c in checksum])

    def part1(self) -> str:
        state = [c == '1' for c in self.data_lines()[0]]
        return self.checksum(state, 272)

    def part2(self) -> str:
        state = [c == '1' for c in self.data_lines()[0]]
        return self.checksum(state, 35651584)
