class Day:
    def __init__(self, *, filename, part):
        self._filename = filename
        self._part = int(part)

    def data(self) -> str:
        with open(self._filename) as file:
            return file.read()

    def data_lines(self) -> list[str]:
        return self.data().splitlines()

    def run(self):
        return self.part1() if self._part == 1 else self.part2()

    def part1(self):
        raise NotImplementedError("Write part 1 by hand")

    def part2(self):
        raise NotImplementedError("Write part 2 by hand")
