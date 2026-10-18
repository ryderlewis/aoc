from .day import Day
import json
import re


class Day12(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        line = self.data_lines()[0]
        return str(sum(map(int, (s.group(0) for s in re.finditer(r'-?\d+', line)))))

    def part2(self) -> str:
        line = self.data_lines()[0]
        obj = json.loads(line)
        return str(self.obj_sum(obj))

    def obj_sum(self, obj):
        if isinstance(obj, dict):
            if any(v == "red" for v in obj.values()):
                return 0
            return sum(self.obj_sum(v) for v in obj.values())
        elif isinstance(obj, list):
            return sum(self.obj_sum(v) for v in obj)
        elif isinstance(obj, int):
            return obj
        else:
            return 0

