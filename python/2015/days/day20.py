from typing import Iterable

from .day import Day

class Day20(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        num = int(self.data_lines()[0])
        for house_num, num_gifts in self.gift_counts(num):
            if num_gifts >= num:
                return str(house_num)

    def part2(self) -> str:
        num = int(self.data_lines()[0])
        for house_num, num_gifts in self.gift_counts_2(num):
            if num_gifts >= num:
                return str(house_num)

    @staticmethod
    def gift_counts(target_num: int) -> Iterable[tuple[int, int]]:
        max_house_number = target_num//10
        cache = [0 for _ in range(max_house_number + 1)]
        for elf in range(1, max_house_number + 1):
            for h in range(elf, max_house_number + 1, elf):
                cache[h] += elf * 10
            yield elf, cache[elf]

    @staticmethod
    def gift_counts_2(target_num: int) -> Iterable[tuple[int, int]]:
        max_house_number = target_num//10
        cache = [0 for _ in range(max_house_number + 1)]
        for elf in range(1, max_house_number + 1):
            for i, h in enumerate(range(elf, max_house_number + 1, elf), 1):
                cache[h] += elf * 11
                if i == 50:
                    break
            yield elf, cache[elf]
