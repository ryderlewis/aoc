from .day import Day
import hashlib


class Day04(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        salt = self.data_lines()[0].strip()
        i = 1
        while True:
            md5_hash = hashlib.md5(f"{salt}{i}".encode()).hexdigest()
            if md5_hash.startswith("00000"):
                return str(i)
            i += 1

    def part2(self) -> str:
        salt = self.data_lines()[0].strip()
        i = 1
        while True:
            md5_hash = hashlib.md5(f"{salt}{i}".encode()).hexdigest()
            if md5_hash.startswith("000000"):
                return str(i)
            i += 1
