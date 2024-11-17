from typing import Iterator

from .day import Day
from collections import namedtuple
import re

Ingredient = namedtuple('Ingredient', 'name, capacity durability flavor texture calories')


class Day15(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        ingredients = self.parse()
        best_score = 0
        for counts in self.count_generator(len(ingredients), 100):
            capacity, durability, flavor, texture = 0, 0, 0, 0
            for i, c in zip(ingredients, counts):
                capacity += i.capacity * c
                durability += i.durability * c
                flavor += i.flavor * c
                texture += i.texture * c
            score = max(capacity,0) * max(durability,0) * max(flavor,0) * max(texture,0)
            if score > best_score:
                best_score = score
        return f"{best_score}"

    def part2(self) -> str:
        ingredients = self.parse()
        best_score = 0
        for counts in self.count_generator(len(ingredients), 100):
            capacity, durability, flavor, texture, calories = 0, 0, 0, 0, 0
            for i, c in zip(ingredients, counts):
                capacity += i.capacity * c
                durability += i.durability * c
                flavor += i.flavor * c
                texture += i.texture * c
                calories += i.calories * c
            if calories != 500:
                continue
            score = max(capacity,0) * max(durability,0) * max(flavor,0) * max(texture,0)
            if score > best_score:
                best_score = score
        return f"{best_score}"

    def parse(self) -> list[Ingredient]:
        ret = []
        for line in self.data_lines():
            name, rest = line.split(':')
            ingredient = Ingredient(name, *[int(m.group(0)) for m in re.finditer(r'-?\d+', rest)])
            ret.append(ingredient)
        return ret

    def count_generator(self, item_count: int, num: int) -> Iterator[tuple[int, ...]]:
        if item_count == 1:
            yield (num,)
            return

        for i in range(num+1):
            for sub in self.count_generator(item_count-1, num-i):
                yield (i,) + sub