from .day import Day
from dataclasses import dataclass
from re import match


@dataclass(frozen=True)
class Coordinate:
    x: int
    y: int


@dataclass
class Item:
    name: str
    position: Coordinate | None = None
    between: tuple[Item|str, Item|str] | None = None
    rel_position: Coordinate | None = None
    rel_from: Item | str | None = None

    def get_position(self) -> Coordinate:
        if self.position is None:
            if self.between:
                p1 = self.between[0].get_position()
                p2 = self.between[1].get_position()
                self.position = Coordinate(x=(p1.x + p2.x)//2, y=(p1.y + p2.y)//2)
            elif self.rel_from:
                pr = self.rel_from.get_position()
                self.position = Coordinate(x=pr.x + self.rel_position.x, y=pr.y + self.rel_position.y)

        if self.position is None:
            raise "Oh shit"
        return self.position

    def resolve(self, items: dict[str, Item]) -> None:
        to_check = [self.rel_from]
        if self.between:
            to_check.append(self.between[0])
            to_check.append(self.between[1])

        for c in to_check:
            if isinstance(c, str) and c not in items:
                items[c] = Item(name=c)

    def update(self, items: dict[str, Item]) -> None:
        if self.rel_from:
            self.rel_from = items[self.rel_from]
        if self.between:
            self.between = (items[self.between[0]], items[self.between[1]])

    @staticmethod
    def from_str(s: str) -> Item: 
        """
        X is at 123,456 means that location X is at coordinates 123,456.
        Y is -2,+8 from X means that location Y's coordinates can be found by starting at location X and then going -2,+8 from there. (So, if X were at 123,456, then Y would be at 121,464.)
        Z is between X and Y means that location Z is exactly halfway between locations X and Y. (So, if X were at 123,456 and Y were at 121,464, then Z would be at 122,460.)
        """
        m_at = match(r'(\w+) is at ([\-+\d]+),([\-+\d]+)', s)
        m_from = match(r'(\w+) is ([\-+\d]+),([\-+\d]+) from (\w+)', s)
        m_between = match(r'(\w+) is between (\w+) and (\w+)', s)

        if m_at:
            name, x, y = m_at.groups()
            return Item(name=name, position=Coordinate(x=int(x), y=int(y)))
        elif m_from:
            name, x, y, fro = m_from.groups()
            return Item(name=name, rel_position=Coordinate(x=int(x), y=int(y)), rel_from=fro)
        elif m_between:
            name, fro, to = m_between.groups()
            return Item(name=name, between=(fro, to))
        else:
            raise Exception(f"Oh fuck: {s=}")

class Day07(Day):
    def part1(self):
        items = self._parse()
        p = items["SHOVEL"].get_position()
        return f"{p.x},{p.y}"

    def part2(self):
        pass

    def _parse(self) -> dict[str, Item]:
        items: dict[str, Item] = {}
        for line in self.data_lines():
            item = Item.from_str(line)
            items[item.name] = item
        for i in list(items.values()):
            i.resolve(items)
        for i in items.values():
            i.update(items)
        return items
