from .day import Day
from collections import deque


class ElfNode:
    def __init__(self, number: int):
        self.number = number
        self.prev_elf = None
        self.next_elf = None

    def set_next(self, other: "ElfNode") -> None:
        self.next_elf = other
        other.prev_elf = self

    def set_prev(self, other: "ElfNode") -> None:
        self.prev_elf = other
        other.next_elf = self

    def eliminate(self) -> "ElfNode":
        if self.next_elf:
            self.next_elf.prev_elf = self.prev_elf
        if self.prev_elf:
            self.prev_elf.next_elf = self.next_elf
        return self.next_elf


class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def remaining(count: int) -> int:
        d = deque([n for n in range(1, count+1)])
        while True:
            stealer = d.popleft()
            if not d:
                return stealer
            d.popleft()
            d.append(stealer)

    def part1(self) -> str:
        return str(self.remaining(int(self.data_lines()[0])))

    def part2(self) -> str:
        # first, create the doubly-linked list of elves
        first_elf = ElfNode(1)
        prev_elf = first_elf
        elf_count = int(self.data_lines()[0])
        for i in range(2, elf_count+1):
            next_elf = ElfNode(i)
            prev_elf.set_next(next_elf)
            prev_elf = next_elf
        prev_elf.set_next(first_elf)

        mid_elf = first_elf
        for _ in range(elf_count//2):
            mid_elf = mid_elf.next_elf

        print(f"Starting out, {first_elf.number=}, {mid_elf.number=}")

        while elf_count > 1:
            # print(f"Eliminating {mid_elf.number=}")
            mid_elf = mid_elf.eliminate()
            elf_count -= 1
            if elf_count % 2 == 0:
                mid_elf = mid_elf.next_elf
        return str(mid_elf.number)
