from .day import Day


class KeyPad:
    def __init__(self, part1: bool):
        if part1:
            self.map = {
                "1": dict(U="1", D="4", L="1", R="2"),
                "2": dict(U="2", D="5", L="1", R="3"),
                "3": dict(U="3", D="6", L="2", R="3"),
                "4": dict(U="1", D="7", L="4", R="5"),
                "5": dict(U="2", D="8", L="4", R="6"),
                "6": dict(U="3", D="9", L="5", R="6"),
                "7": dict(U="4", D="7", L="7", R="8"),
                "8": dict(U="5", D="8", L="7", R="9"),
                "9": dict(U="6", D="9", L="8", R="9"),
            }
        else:
            self.map = {
                "1": dict(U="1", D="3", L="1", R="1"),
                "2": dict(U="2", D="6", L="2", R="3"),
                "3": dict(U="1", D="7", L="2", R="4"),
                "4": dict(U="4", D="8", L="3", R="4"),
                "5": dict(U="5", D="5", L="5", R="6"),
                "6": dict(U="2", D="A", L="5", R="7"),
                "7": dict(U="3", D="B", L="6", R="8"),
                "8": dict(U="4", D="C", L="7", R="9"),
                "9": dict(U="9", D="9", L="8", R="9"),
                "A": dict(U="6", D="A", L="A", R="B"),
                "B": dict(U="7", D="D", L="A", R="C"),
                "C": dict(U="8", D="C", L="B", R="C"),
                "D": dict(U="B", D="D", L="D", R="D"),
            }

    def process(self, key: str, instructions: str) -> str:
        for i in instructions:
            key = self.map[key][i]
        return key


class Day02(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        return self.code(KeyPad(True))

    def part2(self) -> str:
        return self.code(KeyPad(False))

    def code(self, kp: KeyPad) -> str:
        code = []
        key = "5"
        for line in self.data_lines():
            key = kp.process(key, line)
            code.append(key)
        return ''.join(code)
