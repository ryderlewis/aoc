from typing import Optional

from .day import Day
from abc import ABC, abstractmethod
from dataclasses import dataclass
import re


class Instruction(ABC):
    @abstractmethod
    def perform(self, s: str) -> str:
        ...

    @abstractmethod
    def undo(self, s: str) -> str:
        ...

    @staticmethod
    @abstractmethod
    def parse(line: str) -> Optional["Instruction"]:
        ...


@dataclass
class SwapPosition(Instruction):
    pos1: int
    pos2: int

    def perform(self, s: str) -> str:
        new_s = []
        for i in range(len(s)):
            if i == self.pos1:
                new_s.append(s[self.pos2])
            elif i == self.pos2:
                new_s.append(s[self.pos1])
            else:
                new_s.append(s[i])
        return ''.join(new_s)

    def undo(self, s: str) -> str:
        return self.perform(s)

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^swap position (\d+) with position (\d+)$', line):
            return SwapPosition(int(m.group(1)), int(m.group(2)))


@dataclass
class SwapLetter(Instruction):
    let1: str
    let2: str

    def perform(self, s: str) -> str:
        new_str = []
        for c in s:
            if c == self.let1:
                new_str.append(self.let2)
            elif c == self.let2:
                new_str.append(self.let1)
            else:
                new_str.append(c)
        return ''.join(new_str)

    def undo(self, s: str) -> str:
        return self.perform(s)

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^swap letter (\w) with letter (\w)$', line):
            return SwapLetter(m.group(1), m.group(2))


@dataclass
class RotateSteps(Instruction):
    direction: str
    steps: int

    def perform(self, s: str) -> str:
        rot = self.steps % len(s)
        if self.direction == 'right':
            return s[-rot:] + s[:-rot]
        elif self.direction == 'left':
            return s[rot:] + s[:rot]
        else:
            raise ValueError(self.direction)

    def undo(self, s: str) -> str:
        rot = self.steps % len(s)
        if self.direction == 'left':
            return s[-rot:] + s[:-rot]
        elif self.direction == 'right':
            return s[rot:] + s[:rot]
        else:
            raise ValueError(self.direction)

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^rotate (left|right) (\d+) steps?$', line):
            return RotateSteps(m.group(1), int(m.group(2)))


@dataclass
class RotateBasedOnLetter(Instruction):
    letter: str

    def perform(self, s: str) -> str:
        rot = s.find(self.letter)
        assert rot >= 0
        if rot >= 4:
            rot += 2
        else:
            rot += 1
        rot %= len(s)
        return s[-rot:] + s[:-rot]

    def undo(self, s: str) -> str:
        # length of 8 (index 0-7)
        # 0 -> rot1, 1
        # 1 -> rot2, 3
        # 2 -> rot3, 5
        # 3 -> rot4, 7
        # 4 -> rot6, 2
        # 5 -> rot7, 4
        # 6 -> rpt8, 6
        # 7 -> rot9, 0
        rots = {
            1: 1,
            3: 2,
            5: 3,
            7: 4,
            2: 6,
            4: 7,
            6: 8,
            0: 9,
        }
        rot = rots[s.find(self.letter)] % len(s)
        return s[rot:] + s[:rot]

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^rotate based on position of letter (\w)$', line):
            return RotateBasedOnLetter(m.group(1))


@dataclass
class ReversePositions(Instruction):
    pos1: int
    pos2: int

    def perform(self, s: str) -> str:
        assert self.pos1 <= self.pos2
        return s[:self.pos1] + ''.join(reversed(s[self.pos1:self.pos2+1])) + s[self.pos2+1:]

    def undo(self, s: str) -> str:
        return self.perform(s)

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^reverse positions (\d+) through (\d+)$', line):
            return ReversePositions(int(m.group(1)), int(m.group(2)))


@dataclass
class MovePositions(Instruction):
    pos1: int
    pos2: int

    def perform(self, s: str) -> str:
        return self._perform(s, self.pos1, self.pos2)

    def undo(self, s: str) -> str:
        return self._perform(s, self.pos2, self.pos1)

    @staticmethod
    def _perform(s: str, pos1: int, pos2: int) -> str:
        if pos1 == pos2:
            return s

        new_s = []
        for i in range(len(s)):
            if i == pos1:
                pass
            else:
                new_s.append(s[i])
        new_s[pos2:pos2] = [s[pos1]]
        return ''.join(new_s)

    @staticmethod
    def parse(line: str) -> Optional["Instruction"]:
        if m := re.match(r'^move position (\d+) to position (\d+)$', line):
            return MovePositions(int(m.group(1)), int(m.group(2)))


class Day21(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        instructions = self.parse()
        s = 'abcdefgh'
        for i in instructions:
            start_s = s
            s = i.perform(s)
            print(f"{i=}, {start_s=}, {s=}")
            assert len(s) == len(start_s)
        return s

    def part2(self) -> str:
        instructions = self.parse()
        s = 'fbgdceah'
        for i in reversed(instructions):
            start_s = s
            s = i.undo(s)
            print(f"{i=}, {start_s=}, {s=}")
            assert i.perform(s) == start_s
        return s

    def parse(self) -> list[Instruction]:
        instructions = []
        for line in self.data_lines():
            if i := SwapPosition.parse(line):
                instructions.append(i)
            elif i := SwapLetter.parse(line):
                instructions.append(i)
            elif i := RotateSteps.parse(line):
                instructions.append(i)
            elif i := RotateBasedOnLetter.parse(line):
                instructions.append(i)
            elif i := ReversePositions.parse(line):
                instructions.append(i)
            elif i := MovePositions.parse(line):
                instructions.append(i)
            else:
                raise ValueError(line)
        return instructions
