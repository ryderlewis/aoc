from .day import Day
from dataclasses import dataclass
from re import match
from itertools import product
from collections import deque


@dataclass
class Button:
    text: str
    op: str
    num1: str
    num2: str

    def push(self, inp: str) -> str:
        i = int(inp)

        match self.op:
            case 'oct':
                return oct(i)[2:]
            case 'bksp':
                return str(i // 10)
            case '*':
                return str(i * int(self.num1))
            case '/':
                return str(i // int(self.num1))
            case '->':
                return inp.replace(self.num1, self.num2)
            case None:
                return str(i * 10 + int(self.num1))

        return str(i)

    @staticmethod
    def from_str(s: str) -> "Button":
        """
        [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is replaced with A instead.) So, if the screen currently shows 0, pushing [3] once would change the value to 3, and pushing it a second time would change the value to 33.
        [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing [*11] would change the value to 1353.
        [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently shows 118, pushing [/7] would change the value to 16; pushing [/7] again would change the value to 2.
        [A->B]: When pressed, replaces all instances of A in the displayed value with B. If the screen currently shows 101, pushing [1->8] would change the value to 808. If the screen currently shows 0, pushing [0->8] would change the value to 8.
        [oct]: When pressed, replaces the displayed value with the digits of its octal representation. If the screen currently shows 123, pushing [oct] would change the value to 173; pushing [oct] a second time would change the value to 255.
        [bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed value only had one digit, the value becomes 0 instead.) If the screen currently shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
        """
        m = match(r'\[([\*/]|oct|bksp)?(\d*)(\D*)(\d*)\]', s)
        op1, num1, op2, num2 = m.groups()
        op = ''.join([x for x in (op1, op2) if x is not None]) or None
        text = ''.join([g for g in m.groups() if g is not None]) or None
        return Button(text, op or None, num1 or None, num2 or None)


class Day05(Day):
    def part1(self):
        outputs = set()
        buttons = self._parse()
        for n in range(1, 4):
            for res in product(buttons, repeat=n):
                s = '0'
                for r in res:
                    s = r.push(s)
                outputs.add(s)
        return sum(int(o) for o in outputs)

    def part2(self):
        buttons = self._parse()
        inst = deque(['0'])
        seen = set()
        while inst:
            num = inst.popleft()
            if num not in seen:
                seen.add(num)
                for b in buttons:
                    n = b.push(num)
                    if len(n) <= 4:
                        inst.append(n)
        return sum(int(o) for o in seen)

    def _parse(self) -> tuple[Button, ...]:
        return tuple(Button.from_str(s) for s in self.data_lines()[0].split(' '))
