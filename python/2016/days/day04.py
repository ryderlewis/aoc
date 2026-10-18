from .day import Day
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Room:
    name: str
    sector: int
    checksum: str

    def is_real(self) -> bool:
        c = Counter([c for c in self.name if c.isalpha()])
        common = sorted(c.items(), key=lambda x: (-x[1], x[0]))
        checksum = ''.join([c[0] for c in common[:5]])
        return checksum == self.checksum

    def real_name(self) -> str:
        cipher = [chr(o) for o in range(ord('a'), ord('z') + 1)]
        output = []
        for c in self.name:
            if c == '-':
                output.append(' ')
            else:
                idx = ord(c)-ord('a')
                idx += self.sector
                idx %= len(cipher)
                output.append(cipher[idx])
        return ''.join(output)

    @staticmethod
    def from_str(s: str) -> "Room":
        vals = s.split('-')
        sector, checksum = vals[-1].rstrip(']').split('[')
        return Room(
            name='-'.join(vals[:-1]),
            sector=int(sector),
            checksum=checksum,
        )


class Day04(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        rooms = [Room.from_str(line) for line in self.data_lines()]
        return str(sum(r.sector for r in rooms if r.is_real()))

    def part2(self) -> str:
        rooms = [Room.from_str(line) for line in self.data_lines()]
        for r in rooms:
            # print(f"{r.real_name()}: {r.sector}")
            if r.real_name() == "northpole object storage":
                return str(r.sector)
        return ""