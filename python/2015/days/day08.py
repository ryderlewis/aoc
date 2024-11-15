from .day import Day


class Day08(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        len1 = 0
        len2 = 0
        for line in self.data_lines():
            len1 += len(line)
            assert line[0] == '"' and line[-1] == '"'
            line = line[1:-1]
            i = 0
            while i < len(line):
                if line[i] == '\\':
                    if line[i+1] in {'\\', '"'}:
                        i += 1
                    elif line[i+1] == 'x':
                        i += 3
                    else:
                        raise ValueError(f"bad escape sequence in {line=}")
                i += 1
                len2 += 1
        return str(len1-len2)

    def part2(self) -> str:
        len1 = 0
        len2 = 0
        for line in self.data_lines():
            len1 += len(line)
            len2 += 2  # for the quotes
            len2 += len(line)
            for c in line:
                if c in '"\\':
                    len2 += 1
        return str(len2-len1)