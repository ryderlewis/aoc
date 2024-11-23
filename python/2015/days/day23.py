from .day import Day
from enum import Enum

class Instruction(Enum):
    """
    hlf r sets register r to half its current value, then continues with the next instruction.
    tpl r sets register r to triple its current value, then continues with the next instruction.
    inc r increments register r, adding 1 to it, then continues with the next instruction.
    jmp offset is a jump; it continues with the instruction offset away relative to itself.
    jie r, offset is like jmp, but only jumps if register r is even ("jump if even").
    jio r, offset is like jmp, but only jumps if register r is 1 ("jump if one", not odd).
    """
    HLF = "hlf"
    TPL = "tpl"
    INC = "inc"
    JMP = "jmp"
    JIE = "jie"
    JIO = "jio"


class Day23(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        return str(self.run_until_stop(0, 0))

    def part2(self) -> str:
        return str(self.run_until_stop(1, 0))

    def run_until_stop(self, a: int, b: int) -> int:
        instructions = self.parse()
        registers = dict(a=a, b=b)
        i = 0
        while 0 <= i < len(instructions):
            inst, reg, val = instructions[i]
            if inst == Instruction.HLF:
                registers[reg] //= 2
                i += 1
            if inst == Instruction.TPL:
                registers[reg] *= 3
                i += 1
            if inst == Instruction.INC:
                registers[reg] += 1
                i += 1
            if inst == Instruction.JMP:
                i += val
            if inst == Instruction.JIE:
                if registers[reg] % 2 == 0:
                    i += val
                else:
                    i += 1
            if inst == Instruction.JIO:
                if registers[reg] == 1:
                    i += val
                else:
                    i += 1
        return registers['b']

    def parse(self) -> list[tuple[Instruction, str, int]]:
        instructions = []
        for line in self.data_lines():
            parts = line.replace(',', '').split()
            inst = Instruction(parts[0])
            if inst in (Instruction.HLF, Instruction.TPL, Instruction.INC):
                instructions.append((inst, parts[1], 0))
            elif inst in (Instruction.JIE, Instruction.JIO):
                instructions.append((inst, parts[1], int(parts[2])))
            elif inst == Instruction.JMP:
                instructions.append((inst, "", int(parts[1])))
            else:
                raise ValueError(line)
        return instructions
