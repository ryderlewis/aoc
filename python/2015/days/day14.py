from collections import defaultdict

from .day import Day
import re

class Reindeer:
    def __init__(self, name, km_per_sec, fly_sec, rest_sec):
        self.name = name
        self.km_per_sec = int(km_per_sec)
        self.fly_sec = int(fly_sec)
        self.rest_sec = int(rest_sec)

    def how_far(self, seconds: int):
        cycle_seconds = self.fly_sec + self.rest_sec
        cycle_count = seconds // cycle_seconds
        extra_seconds = seconds % cycle_seconds
        fly_seconds = cycle_count * self.fly_sec + min(self.fly_sec, extra_seconds)
        return fly_seconds * self.km_per_sec

class Day14(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        deer = self.parse()
        return str(max(d.how_far(2503) for d in deer))

    def part2(self) -> str:
        deer = self.parse()
        scores = defaultdict(int)
        for i in range(1, 2504):
            winning = max(d.how_far(i) for d in deer)
            for d in deer:
                if d.how_far(i) == winning:
                    scores[d.name] += 1
        return str(max(scores.values()))

    def parse(self) -> list[Reindeer]:
        deer = []
        for line in self.data_lines():
            m = re.match(r"^(\w+) can fly (\d+) km/s for (\d+) seconds, but then must rest for (\d+) seconds.", line)
            assert m is not None
            deer.append(Reindeer(*m.groups()))
        return deer
