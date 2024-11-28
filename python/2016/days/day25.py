from typing import Iterable

from .day import Day
from dataclasses import dataclass
from enum import Enum

class Action(Enum):
    CPY = "cpy"
    INC = "inc"
    DEC = "dec"
    JNZ = "jnz"
    TGL = "tgl"
    OUT = "out"

@dataclass
class Instruction:
    action: Action
    val1: int | str
    val2: int | str | None


class Machine:
    def __init__(self):
        self.registers: dict[str, int] = {}
        self.reset()

    def reset(self, a: int = 0, b: int = 0, c: int = 0, d: int = 0) -> None:
        self.registers = dict(a=a, b=b, c=c, d=d)

    def run(
            self,
            instructions: list[Instruction],
            a: int = 0,
            b: int = 0,
            c: int = 0,
            d: int = 0,
            debug: bool = False,
    ) -> Iterable[int]:
        self.reset(a, b, c, d)
        idx = 0
        instruction = instructions[idx]
        iteration = 0

        def debug_func() -> None:
            if not debug:
                return
            nonlocal instruction, idx
            print(f"{idx=}, {instruction=}, {self.registers=}")

        while 0 <= idx < len(instructions):
            iteration += 1

            if debug and iteration % 10_000_000 == 0:
                print(f"{iteration=}, {idx=}, {instruction=}, {self.registers=}")

            instruction = instructions[idx]
            debug_func()
            if instruction.action == Action.CPY:
                if isinstance(instruction.val2, str):
                    src_val = (instruction.val1 if isinstance(instruction.val1, int)
                               else self.registers[instruction.val1])
                    self.registers[instruction.val2] = src_val
                idx += 1
            elif instruction.action == Action.INC:
                self.registers[instruction.val1] += 1
                idx += 1
            elif instruction.action == Action.DEC:
                self.registers[instruction.val1] -= 1
                idx += 1
            elif instruction.action == Action.JNZ:
                src_val = (instruction.val1 if isinstance(instruction.val1, int)
                           else self.registers[instruction.val1])
                if src_val == 0:
                    idx += 1
                else:
                    idx += (instruction.val2 if isinstance(instruction.val2, int)
                            else self.registers[instruction.val2])
            elif instruction.action == Action.TGL:
                src_val = (instruction.val1 if isinstance(instruction.val1, int)
                           else self.registers[instruction.val1])
                offset = idx + src_val
                if 0 <= offset < len(instructions):
                    inst = instructions[offset]
                    if inst.action == Action.INC:
                        inst.action = Action.DEC
                    elif inst.action in (Action.DEC, Action.TGL):
                        inst.action = Action.INC
                    elif inst.action == Action.JNZ:
                        inst.action = Action.CPY
                    elif inst.action == Action.CPY:
                        inst.action = Action.JNZ
                    else:
                        raise RuntimeError(inst)
                idx += 1
            elif instruction.action == Action.OUT:
                yield self.registers[instruction.val1]
                idx += 1
            else:
                raise ValueError(f"{idx=}, {instruction=}")


class Day25(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine()
        instructions = self.parse()
        a = 0
        while True:
            success_len = 0
            for val in machine.run(instructions, a=a):
                if val == success_len % 2:
                    success_len += 1
                else:
                    break
                if success_len >= 100:
                    return str(a)
            a += 1

    def part2(self) -> str:
        return ""

    def parse(self) -> list[Instruction]:
        ret = []
        for line in self.data_lines():
            parts = line.split()
            action = Action(parts.pop(0))
            val1 = parts.pop(0)
            if not val1.isalpha():
                val1 = int(val1)
            if parts:
                val2 = parts[0]
                if not val2.isalpha():
                    val2 = int(val2)
            else:
                val2 = None
            ret.append(Instruction(action, val1, val2))
        return ret
