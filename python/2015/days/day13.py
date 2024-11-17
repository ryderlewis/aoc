from .day import Day
import re
from itertools import permutations


class Person:
    def __init__(self, name: str):
        self.name = name
        self.happiness: dict["Person", int] = {}

    def add_happiness(self, person: "Person", happiness: int) -> None:
        self.happiness[person] = happiness


class Day13(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        happiest = 0
        for perm in permutations(self.parse()):
            happiness = 0
            for i in range(len(perm)):
                a, b = perm[i], perm[(i+1)%len(perm)]
                happiness += a.happiness[b]
                happiness += b.happiness[a]
            happiest = max(happiest, happiness)
        return str(happiest)

    def part2(self) -> str:
        happiest = 0
        for perm in permutations(self.parse(include_me=True)):
            happiness = 0
            for i in range(len(perm)):
                a, b = perm[i], perm[(i+1)%len(perm)]
                happiness += a.happiness[b]
                happiness += b.happiness[a]
            happiest = max(happiest, happiness)
        return str(happiest)

    def parse(self, include_me: bool = False) -> list[Person]:
        peeps = {}
        for line in self.data_lines():
            m = re.match(r'^(\w+) would (gain|lose) (\d+) happiness units by sitting next to (\w+)\.$', line)
            assert m is not None
            name_a, neg, points, name_b = m.groups()
            person_a = peeps.setdefault(name_a, Person(name_a))
            person_b = peeps.setdefault(name_b, Person(name_b))
            points = int(points) if neg == 'gain' else -int(points)
            person_a.add_happiness(person_b, points)
        if include_me:
            me = Person("Me")
            for p in peeps.values():
                me.add_happiness(p, 0)
                p.add_happiness(me, 0)
            peeps["Me"] = me
        return list(peeps.values())