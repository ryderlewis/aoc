from .day import Day
from collections import namedtuple

Sue = namedtuple('Sue', (
    'number',
    'children',
    'cats',
    'samoyeds',
    'pomeranians',
    'akitas',
    'vizslas',
    'goldfish',
    'trees',
    'cars',
    'perfumes',
))


class Day16(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.real_sue = Sue(
            number=None,
            children=3,
            cats=7,
            samoyeds=2,
            pomeranians=3,
            akitas=0,
            vizslas=0,
            goldfish=5,
            trees=3,
            cars=2,
            perfumes=1,
        )

    def part1(self) -> str:
        for sue in self.parse():
            if all(s is None or ms == s for ms, s in zip(self.real_sue[1:], sue[1:])):
                return sue.number
        return None

    def part2(self) -> str:
        for sue in self.parse():
            sue_matches = True
            if not (self.real_sue.children == sue.children or sue.children is None):
                sue_matches = False
            if not (sue.cats is None or self.real_sue.cats < sue.cats):
                sue_matches = False
            if not (self.real_sue.samoyeds == sue.samoyeds or sue.samoyeds is None):
                sue_matches = False
            if not (sue.pomeranians is None or self.real_sue.pomeranians > sue.pomeranians):
                sue_matches = False
            if not (self.real_sue.akitas == sue.akitas or sue.akitas is None):
                sue_matches = False
            if not (self.real_sue.vizslas == sue.vizslas or sue.vizslas is None):
                sue_matches = False
            if not (sue.goldfish is None or self.real_sue.goldfish > sue.goldfish):
                sue_matches = False
            if not (sue.trees is None or self.real_sue.trees < sue.trees):
                sue_matches = False
            if not (self.real_sue.cars == sue.cars or sue.cars is None):
                sue_matches = False
            if not (self.real_sue.perfumes == sue.perfumes or sue.perfumes is None):
                sue_matches = False
            if sue_matches:
                return sue.number
        return None

    def parse(self) -> list[Sue, ...]:
        ret = []
        for line in self.data_lines():
            sue, line = line.split(': ', 1)
            d = dict(
                number=int(sue.split()[1]),
                children=None,
                cats=None,
                samoyeds=None,
                pomeranians=None,
                akitas=None,
                vizslas=None,
                goldfish=None,
                trees=None,
                cars=None,
                perfumes=None,
            )
            things = line.split(', ')
            for thing in things:
                thing, count = thing.split(': ')
                d[thing] = int(count)
            ret.append(Sue(**d))
        return ret