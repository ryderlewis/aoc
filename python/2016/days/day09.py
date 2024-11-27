from .day import Day


class Day09(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        line = self.data_lines()[0]
        output_len = 0
        i = 0
        while i < len(line):
            c = line[i]
            if c == '(':
                j = line.find(')', i)
                instruction = line[i+1:j]
                chars, count = map(int, instruction.split('x'))
                output_len += chars * count
                i = j + 1 + chars
            else:
                output_len += 1
                i += 1
        return str(output_len)

    def part2(self) -> str:
        return "dayXX 2"
