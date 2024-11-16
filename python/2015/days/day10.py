from typing import Iterable

from .day import Day

class Day10(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def say(nums: Iterable[int]) -> Iterable[int]:
        last_num = None
        count = 0
        for num in nums:
            if num != last_num:
                if last_num is not None:
                    yield count
                    yield last_num
                last_num = num
                count = 1
            else:
                count += 1
        yield count
        yield last_num

    def part1(self) -> str:
        nums = map(int, self.data_lines()[0])
        for _ in range(40):
            nums = self.say(nums)
        return str(sum(1 for _ in nums))


    def part2(self) -> str:
        nums = map(int, self.data_lines()[0])
        for _ in range(50):
            nums = self.say(nums)
        return str(sum(1 for _ in nums))
