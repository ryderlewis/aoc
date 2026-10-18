from .day import Day
from collections import deque


class Day07(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        count = 0
        for line in self.data_lines():
            bracket_level = 0
            has_abba = False
            has_bracket_abba = False
            for i, c in enumerate(line):
                if c == '[':
                    bracket_level += 1
                elif c == ']':
                    bracket_level -= 1
                elif i >= 3:
                    if line[i-3] == c and line[i-2] == line[i-1] and line[i-1] != c:
                        if bracket_level > 0:
                            has_bracket_abba = True
                        else:
                            has_abba = True
            if has_abba and not has_bracket_abba:
                count += 1
        return str(count)

    def part2(self) -> str:
        count = 0
        for line in self.data_lines():
            bracket_level = 0
            sequences = set()
            bracket_sequences = set()
            for i, c in enumerate(line):
                if c == '[':
                    bracket_level += 1
                elif c == ']':
                    bracket_level -= 1
                elif i >= 2:
                    if line[i-2] == c and line[i-1] != c and line[i-1].isalpha():
                        if bracket_level > 0:
                            bracket_sequences.add(line[i-2:i+1])
                        else:
                            sequences.add(line[i-2:i+1])
            if any(s[1]+s[0]+s[1] in bracket_sequences for s in sequences):
                count += 1
        return str(count)
