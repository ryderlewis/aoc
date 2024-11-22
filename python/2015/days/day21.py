import math
from typing import Iterable

from .day import Day
from enum import Enum
from itertools import combinations


class Player:
    def __init__(self, hit_points: int, damage: int, armor: int):
        self.hit_points = hit_points
        self.damage = damage
        self.armor = armor

    def turns_to_kill(self, other: "Player"):
        damage_per_turn = max(1, self.damage - other.armor)
        return math.ceil(other.hit_points / damage_per_turn)


class ItemType(Enum):
    WEAPON = 'weapon'
    ARMOR = 'armor'
    RING = 'ring'

class Item:
    def __init__(self, item_type: ItemType, name: str, cost: int, damage: int, armor: int):
        self.item_type = item_type
        self.name = name
        self.cost = cost
        self.damage = damage
        self.armor = armor

    def __lt__(self, other: "Item"):
        if self.cost != other.cost:
            return self.cost < other.cost
        return self.name < other.name

    @staticmethod
    def item_shop() -> list["Item"]:
        return [
            Item(ItemType.WEAPON, "Dagger", 8, 4, 0),
            Item(ItemType.WEAPON, "Shortsword", 10, 5, 0),
            Item(ItemType.WEAPON, "Warhammer", 25, 6, 0),
            Item(ItemType.WEAPON, "Longsword", 40, 7, 0),
            Item(ItemType.WEAPON, "Greataxe", 74, 8, 0),
            Item(ItemType.ARMOR, "Leather", 13, 0, 1),
            Item(ItemType.ARMOR, "Chainmail", 31, 0, 2),
            Item(ItemType.ARMOR, "Splintmail", 53, 0, 3),
            Item(ItemType.ARMOR, "Bandedmail", 75, 0, 4),
            Item(ItemType.ARMOR, "Platemail", 102, 0, 5),
            Item(ItemType.RING, "Damage +1", 25, 1, 0),
            Item(ItemType.RING, "Damage +2", 50, 2, 0),
            Item(ItemType.RING, "Damage +3", 100, 3, 0),
            Item(ItemType.RING, "Defense +1", 20, 0, 1),
            Item(ItemType.RING, "Defense +2", 40, 0, 2),
            Item(ItemType.RING, "Defense +3", 80, 0, 3),
        ]

class Day21(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        boss = self.parse_boss()
        for cost, items in self.item_options():
            player = Player(
                hit_points=100,
                armor=sum(i.armor for i in items),
                damage=sum(i.damage for i in items),
            )
            if player.turns_to_kill(boss) <= boss.turns_to_kill(player):
                return str(cost)

    def part2(self) -> str:
        boss = self.parse_boss()
        for cost, items in reversed(self.item_options()):
            player = Player(
                hit_points=100,
                armor=sum(i.armor for i in items),
                damage=sum(i.damage for i in items),
            )
            if player.turns_to_kill(boss) > boss.turns_to_kill(player):
                return str(cost)

    @staticmethod
    def item_options(weapon_count: int = 1, max_armor: int = 1, max_rings: int = 2) -> list[tuple[int, tuple[Item, ...]]]:
        available_items = Item.item_shop()
        weapons = sorted([i for i in available_items if i.item_type == ItemType.WEAPON], key=lambda x: x.cost)
        armors = sorted([i for i in available_items if i.item_type == ItemType.ARMOR], key=lambda x: x.cost)
        rings = sorted([i for i in available_items if i.item_type == ItemType.RING], key=lambda x: x.cost)

        options = []
        for armor_count in range(max_armor + 1):
            for ring_count in range(max_rings + 1):
                for weapon in weapons:
                    for armor in combinations(armors, armor_count):
                        for ring in combinations(rings, ring_count):
                            equipment = (weapon,) + armor + ring
                            cost = sum(i.cost for i in equipment)
                            options.append((cost, equipment))
        return sorted(options)

    def parse_boss(self) -> Player:
        hp, d, a = 0, 0, 0
        for line in self.data_lines():
            label, val = line.split(': ')
            val = int(val)
            if label.startswith('Hit'):
                hp = val
            elif label.startswith('Dam'):
                d = val
            else:
                a = val
        return Player(hit_points=hp, damage=d, armor=a)
