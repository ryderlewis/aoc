from typing import Iterable

from .day import Day
from hashlib import md5


class Day14(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.salt = self.data_lines()[0]

    def which_key(self, md5gen):
        md5s = [next(md5gen)[1] for _ in range(1001)]
        test_idx = 0
        key_count = 0
        while True:
            is_key = False
            for triple in self.triples(md5s[test_idx%len(md5s)], 1):
                quint = triple[0] * 5
                if any(quint in md5s[i] for i in range(len(md5s)) if i != test_idx%len(md5s)):
                    is_key = True
                    print(f"{test_idx=}, {md5s[test_idx%len(md5s)]=}")
                    break
            if is_key:
                key_count += 1
                if key_count == 64:
                    return str(test_idx)
            next_idx, next_md5 = next(md5gen)
            assert next_idx == test_idx + len(md5s)
            md5s[next_idx % len(md5s)] = next_md5
            test_idx += 1

    def part1(self) -> str:
        md5gen = (x for x in self.md5gen())
        return str(self.which_key(md5gen))

    def part2(self) -> str:
        md5gen = (x for x in self.md5gen2())
        return str(self.which_key(md5gen))

    @staticmethod
    def triples(val: str, max_triples: int = None) -> Iterable[str]:
        tcount = 0
        for i in range(2, len(val)):
            if val[i] == val[i-1] == val[i-2]:
                yield val[i-2:i+1]
                tcount += 1
                if max_triples is not None and tcount == max_triples:
                    return

    def md5gen(self) -> Iterable[tuple[int, str]]:
        idx = 0
        while True:
            yield idx, md5(f"{self.salt}{idx}".encode()).hexdigest()
            idx += 1

    def md5gen2(self) -> Iterable[tuple[int, str]]:
        idx = 0
        while True:
            val = md5(f"{self.salt}{idx}".encode()).hexdigest()
            for _ in range(2016):
                val = md5(val.encode()).hexdigest()
            yield idx, val
            idx += 1
