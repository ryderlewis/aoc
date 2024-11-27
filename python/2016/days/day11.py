from .day import Day
from collections import deque
from dataclasses import dataclass
from enum import Enum
from itertools import combinations
import re


class Element(Enum):
    COBALT = "cobalt"
    POLONIUM = "polonium"
    PROMETHIUM = "promethium"
    RUTHENIUM = "ruthenium"
    THULIUM = "thulium"
    ELERIUM = "elerium"
    DILITHIUM = "dilithium"


class Type(Enum):
    MICROCHIP = "microchip"
    GENERATOR = "generator"


@dataclass(frozen=True)
class Object:
    element: Element
    type: Type


class Floor(frozenset):
    def safe(self) -> bool:
        unpaired_microchips = [m for m in self if m.type == Type.MICROCHIP
                               and Object(m.element, Type.GENERATOR) not in self]
        if len(unpaired_microchips) == 0:
            # it's safe if there aren't any unpaired microchips to fry
            return True

        # if there are any unpaired microchips, then any generator will fry it
        return all(o.type == Type.MICROCHIP for o in self)


class Day11(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def get_steps(floors: tuple[Floor, ...]) -> int:
        assert all(f.safe() for f in floors)
        work_items = deque([(0, 0, floors)])
        iterations = 0
        max_steps = 0
        seen = {(0, floors)}
        while work_items:
            steps, my_floor, floors = work_items.popleft()
            if all(len(f) == 0 for f in floors[:-1]):
                return steps

            curr_floor = floors[my_floor]
            iterations += 1

            if steps != max_steps or iterations % 10_000 == 0:
                max_steps = steps
                print(f"{iterations=}, {max_steps=}, {len(work_items)=}")

            # try taking one item at a time, then two items at a time
            for item_count in (1, 2):
                for take_objects in combinations(curr_floor, item_count):
                    new_curr_floor = Floor(curr_floor - set(take_objects))
                    if not new_curr_floor.safe():
                        continue
                    if my_floor > 0:
                        # go down
                        lower_floor = Floor(floors[my_floor-1] | set(take_objects))
                        if lower_floor.safe():
                            new_floors = [f.copy() for f in floors]
                            new_floors[my_floor-1] = lower_floor
                            new_floors[my_floor] = new_curr_floor
                            new_floors = tuple(new_floors)
                            if (my_floor-1, new_floors) not in seen:
                                work_items.append((steps+1, my_floor-1, new_floors))
                                seen.add((my_floor-1, new_floors))
                    if my_floor < len(floors)-1:
                        # go up
                        upper_floor = Floor(floors[my_floor+1] | set(take_objects))
                        if upper_floor.safe():
                            new_floors = [f.copy() for f in floors]
                            new_floors[my_floor+1] = upper_floor
                            new_floors[my_floor] = new_curr_floor
                            new_floors = tuple(new_floors)
                            if (my_floor+1, new_floors) not in seen:
                                work_items.append((steps+1, my_floor+1, new_floors))
                                seen.add((my_floor+1, new_floors))
        return 0

    def part1(self) -> str:
        floors = self.parse()
        return str(self.get_steps(floors))

    def part2(self) -> str:
        floors = self.parse()
        new_floors = [Floor(f) for f in floors]
        new_floors[0] = Floor(floors[0] | {
            Object(Element.ELERIUM, Type.MICROCHIP),
            Object(Element.ELERIUM, Type.GENERATOR),
            Object(Element.DILITHIUM, Type.MICROCHIP),
            Object(Element.DILITHIUM, Type.GENERATOR),
        })
        return str(self.get_steps(tuple(new_floors)))

    def parse(self) -> tuple[Floor, ...]:
        floors = []
        for line in self.data_lines():
            floor = set()
            for match in re.finditer(r'(\w+)(?:-compatible)? (microchip|generator)', line):
                floor.add(Object(Element(match.group(1)), Type(match.group(2))))
            floors.append(Floor(floor))
        return tuple(floors)
