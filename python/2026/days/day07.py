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
    rel_position: list[Coordinate] | None = None
    rel_from: list[Item | str] | None = None
    special: bool = False

    def get_position(self, stack: list[Item] = []) -> Coordinate | None:
        if self.position is None:
            if any(x is self for x in stack):
                return None

            full_stack = stack + [self]
            if self.between:
                for b in self.between:
                    p1 = b[0].get_position(full_stack)
                    p2 = b[1].get_position(full_stack)
                    if p1 and p2:
                        self.position = Coordinate(x=(p1.x + p2.x)//2, y=(p1.y + p2.y)//2)
                        break
            if self.rel_from:
                for rf, rp in zip(self.rel_from, self.rel_position):
                    pr = rf.get_position(full_stack)
                    if pr:
                        self.position = Coordinate(x=pr.x + rp.x, y=pr.y + rp.y)
                        break

        return self.position

    def resolve(self, items: dict[str, Item]) -> None:
        to_check = []
        if self.rel_from:
            to_check.extend(self.rel_from)
        if self.between:
            for b in self.between:
                to_check.append(b[0])
                to_check.append(b[1])

        for c in to_check:
            if isinstance(c, str) and c not in items:
                items[c] = Item(name=c)
                items[c].resolve(items)
            elif isinstance(c, Item) and c.name not in items:
                items[c.name] = c
                c.resolve(items)

    def update(self, items: dict[str, Item]) -> None:
        if self.rel_from:
            self.rel_from = [items[rf] for rf in self.rel_from]
        if self.between:
            self.between = [(items[b[0]], items[b[1]]) for b in self.between]

    def combine(self, item: Item) -> None:
        if item.position:
            if self.position:
                raise Exception("Double position")
            self.position = item.position
        if item.between:
            if self.between is None:
                self.between = []
            self.between.extend(item.between)
        if item.rel_position:
            if self.rel_position is None:
                self.rel_position = []
            self.rel_position.extend(item.rel_position)
        if item.rel_from:
            if self.rel_from is None:
                self.rel_from = []
            self.rel_from.extend(item.rel_from)

        if self.position and (self.between or self.rel_from):
            self.special = True

    def reverse_update(self) -> None:
        if self.rel_from:
            for rf, rp in zip(self.rel_from, self.rel_position):
                other = rf
                if other.rel_from is None:
                    other.rel_from = []
                    other.rel_position = []

                if not any([x is self for x in other.rel_from]):
                    other.rel_from.append(self)
                    other.rel_position.append(Coordinate(x=-rp.x, y=-rp.y))
        if self.between and self.position:
            for b in self.between:
                i1, i2 = b
                if not i1.position and i2.position:
                    i1, i2 = i2, i1
                if i1.position and not i2.position:
                    # update i2 based on i1 and self
                    print(f"YEAH BABY: {i2.name}")
                    i2.position = Coordinate(x=2*self.position.x - i1.position.x, y=2*self.position.y - i1.position.y)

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
            return Item(name=name, rel_position=[Coordinate(x=int(x), y=int(y))], rel_from=[fro])
        elif m_between:
            name, fro, to = m_between.groups()
            return Item(name=name, between=[(fro, to)])

class Day07(Day):
    def part1(self):
        items = self._parse()
        p = items["SHOVEL"].get_position()
        return f"{p.x},{p.y}"

    def part2(self):
        items = self._parse()
        for _ in range(len(items)):
            for i in items.values():
                i.get_position()
                i.reverse_update()
        p = items["X"].get_position()
        return f"{p.x},{p.y}"

    def _parse(self) -> dict[str, Item]:
        items: dict[str, Item] = {}
        for line in self.data_lines():
            item = Item.from_str(line)
            if item.name in items:
                items[item.name].combine(item)
            else:
                items[item.name] = item
        for i in list(items.values()):
            i.resolve(items)
        for i in items.values():
            i.update(items)
        for i in items.values():
            i.reverse_update()
        return items
