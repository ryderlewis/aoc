from .day import Day
from enum import Enum
from collections import defaultdict
import re

class Op(Enum):
    AND = "and"
    OR = "or"
    NOT = "not"
    RSHIFT = "rshift"
    LSHIFT = "lshift"
    ASSIGN = "assign"

class Gate:
    RE_AND = re.compile(r"^(?P<left_input>\w+) AND (?P<right_input>\w+) -> (?P<output>\w+)$")
    RE_OR = re.compile(r"^(?P<left_input>\w+) OR (?P<right_input>\w+) -> (?P<output>\w+)$")
    RE_NOT = re.compile(r"^NOT (?P<input>\w+) -> (?P<output>\w+)$")
    RE_RSHIFT = re.compile(r"^(?P<input>\w+) RSHIFT (?P<val>\d+) -> (?P<output>\w+)$")
    RE_LSHIFT = re.compile(r"^(?P<input>\w+) LSHIFT (?P<val>\d+) -> (?P<output>\w+)$")
    RE_ASSIGN = re.compile(r"^(?P<input>\w+) -> (?P<output>\w+)$")

    def __init__(self, line: str):
        self.output_value = None
        self.left_input_value = None
        self.right_input_value = None

        if match := Gate.RE_AND.match(line):
            self.left_input = match.group("left_input")
            self.right_input = match.group("right_input")
            self.output = match.group("output")
            self.op = Op.AND
        elif match := Gate.RE_OR.match(line):
            self.left_input = match.group("left_input")
            self.right_input = match.group("right_input")
            self.output = match.group("output")
            self.op = Op.OR
        elif match := Gate.RE_NOT.match(line):
            self.left_input = match.group("input")
            self.right_input = None
            self.output = match.group("output")
            self.op = Op.NOT
        elif match := Gate.RE_RSHIFT.match(line):
            self.left_input = match.group("input")
            self.right_input = match.group("val")
            self.output = match.group("output")
            self.op = Op.RSHIFT
        elif match := Gate.RE_LSHIFT.match(line):
            self.left_input = match.group("input")
            self.right_input = match.group("val")
            self.output = match.group("output")
            self.op = Op.LSHIFT
        elif match := Gate.RE_ASSIGN.match(line):
            self.left_input = match.group("input")
            self.right_input = None
            self.output = match.group("output")
            self.op = Op.ASSIGN
        else:
            raise ValueError(f"Unrecognized input: {line}")

        if self.left_input.isdigit():
            self.left_input_value = int(self.left_input, 10)
        if self.right_input is not None and self.right_input.isdigit():
            self.right_input_value = int(self.right_input, 10)

    def __str__(self) -> str:
        if self.op == Op.AND:
            return f"{self.left_input} AND {self.right_input} -> {self.output}"
        elif self.op == Op.OR:
            return f"{self.left_input} OR {self.right_input} -> {self.output}"
        elif self.op == Op.NOT:
            return f"NOT {self.left_input} -> {self.output}"
        elif self.op == Op.RSHIFT:
            return f"{self.left_input} RSHIFT {self.right_input_value} -> {self.output}"
        elif self.op == Op.LSHIFT:
            return f"{self.left_input} LSHIFT {self.right_input_value} -> {self.output}"
        elif self.op == Op.ASSIGN:
            return f"{self.left_input} -> {self.output}"
        else:
            raise RuntimeError(f"Unhandled {self.op=}")

    def calc(self) -> int | None:
        if isinstance(self.output_value, int):
            return self.output_value
        elif self.op == Op.AND:
            if isinstance(self.left_input_value, int) and isinstance(self.right_input_value, int):
                self.output_value = self.left_input_value & self.right_input_value
        elif self.op == Op.OR:
            if isinstance(self.left_input_value, int) and isinstance(self.right_input_value, int):
                self.output_value = self.left_input_value | self.right_input_value
        elif self.op == Op.NOT:
            if isinstance(self.left_input_value, int):
                self.output_value = ~self.left_input_value
        elif self.op == Op.RSHIFT:
            if isinstance(self.left_input_value, int):
                self.output_value = self.left_input_value >> self.right_input_value
        elif self.op == Op.LSHIFT:
            if isinstance(self.left_input_value, int):
                self.output_value = self.left_input_value << self.right_input_value
        elif self.op == Op.ASSIGN:
            if isinstance(self.left_input_value, int):
                self.output_value = self.left_input_value
        else:
            raise RuntimeError(f"Unhandled {self.op=}")
        return self.output_value


class Day07(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        inputs = defaultdict(list)
        outputs = {}

        for line in self.data_lines():
            gate = Gate(line)
            assert str(gate) == line
            gate.calc()
            assert gate.output not in outputs
            outputs[gate.output] = gate
            if gate.left_input is not None and not gate.left_input.isdigit():
                inputs[gate.left_input].append(gate)
            if gate.right_input is not None and not gate.right_input.isdigit():
                inputs[gate.right_input].append(gate)

        while True:
            for output, gate in outputs.items():
                if (val := gate.calc()) is not None:
                    if output == 'a':
                        return str(val)
                    for g in inputs[output]:
                        if g.left_input == output and g.left_input_value is None:
                            g.left_input_value = val
                        if g.right_input == output and g.right_input_value is None:
                            g.right_input_value = val

    def part2(self) -> str:
        # horrible hack, but this is just a copy-paste job
        # with a rewire of wire b
        val_1 = int(self.part1())

        inputs = defaultdict(list)
        outputs = {}

        for line in self.data_lines():
            gate = Gate(line)
            assert str(gate) == line
            if gate.output == 'b':
                gate = Gate(f"{val_1} -> b")
            gate.calc()
            assert gate.output not in outputs
            outputs[gate.output] = gate
            if gate.left_input is not None and not gate.left_input.isdigit():
                inputs[gate.left_input].append(gate)
            if gate.right_input is not None and not gate.right_input.isdigit():
                inputs[gate.right_input].append(gate)

        while True:
            for output, gate in outputs.items():
                if (val := gate.calc()) is not None:
                    if output == 'a':
                        return str(val)
                    for g in inputs[output]:
                        if g.left_input == output and g.left_input_value is None:
                            g.left_input_value = val
                        if g.right_input == output and g.right_input_value is None:
                            g.right_input_value = val


if __name__ == "__main__":
    g = Gate('aa AND bb -> cc')
    assert g.calc() is None
    g.left_input_value = 12
    assert g.calc() is None
    g.right_input_value = 20
    assert g.calc() == 12 & 20
    assert g.output == 'cc'
    assert g.output_value == 12 & 20

    g = Gate('aa OR bb -> cc')
    assert g.calc() is None
    g.left_input_value = 10
    assert g.calc() is None
    g.right_input_value = 20
    assert g.calc() == 10 | 20
    assert g.output == 'cc'
    assert g.output_value == 10 | 20
