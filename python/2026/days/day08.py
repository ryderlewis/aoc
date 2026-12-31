from .day import Day
from dataclasses import dataclass
from bisect import bisect_left

@dataclass
class Input:
    seed: str
    start: int
    length: int


class Day08(Day):
    def part1(self):
        input = self._parse()
        return self._solve(input)

    def part2(self):
        input = self._parse()
        input.start += 100000000000000
        return self._solve(input)

    def _parse(self) -> Input:
        dl = self.data_lines()
        seed = dl[0][6:]
        start = int(dl[1][16:])
        length = int(dl[2][17:])
        return Input(seed, start, length)

    def _solve(self, input: Input) -> str:
        lens = [len(input.seed)]
        while lens[-1] < input.start + input.length:
            lens.append(lens[-1] + len(lens))
        return ''.join([self._char_at(input, input.start + i, lens) for i in range(input.length)])

    def _char_at(self, input: Input, pos: int, lens: list[int]) -> str:
        if pos <= len(input.seed):
            # print(f"{pos=} is in seed: {input.seed[pos-1]}")
            return input.seed[pos-1]

        step = bisect_left(lens, pos)
        assert 0 < step < len(lens)

        # figure out which earlier position populates pos
        len_before = lens[step-1]
        len_after = lens[step]

        start_pos = step
        end_pos = 2 * step - 1
        offset = pos - len_before - 1
        from_pos = end_pos - offset

        # print(f"{pos=}: {step=}, {len_before=}, {len_after=}, {from_pos=}")
        # prior step was n characters starting at offset n (but reversed)
        return self._char_at(input, from_pos, lens)