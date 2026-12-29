from .day import Day
from dataclasses import dataclass, field
from re import match


@dataclass(frozen=True)
class Coordinate:
    x: int
    y: int


@dataclass
class From:
    item: Item
    dist: Coordinate


@dataclass
class Between:
    items: tuple[Item, Item]


@dataclass
class Bookend:
    middle: Item
    other_end: Item


@dataclass
class Item:
    name: str
    position: Coordinate | None = None
    betweens: list[Between] = field(default_factory=list)
    bookends: list[Bookend] = field(default_factory=list)
    froms: list[From] = field(default_factory=list)
    aliases: set[str] = field(default_factory=set)

    def __str__(self):
        name = self.name
        position = self.position
        betweens = [f"({b.items[0].name}, {b.items[1].name})" for b in self.betweens]
        froms = [f.item.name for f in self.froms]
        return f"Item({name=}, {position=}, {betweens=}, {froms=})"

    def get_position(self, visited: set[str], max_depth: int) -> Coordinate | None:
        if self.position or self.name in visited or len(visited) > max_depth:
            return self.position

        visited.add(self.name)
        # print(f"Finding {self.name}, depth={len(visited)}")

        for between in self.betweens:
            if self.position:
                break
            b1, b2 = between.items
            p1 = b1.get_position(visited, max_depth)
            p2 = b2.get_position(visited, max_depth)
            if p1 is not None and p2 is not None:
                self.position = Coordinate((p1.x + p2.x)//2, (p1.y + p2.y)//2)

        for bookend in self.bookends:
            if self.position:
                break
            mid = bookend.middle
            other = bookend.other_end
            midp = mid.get_position(visited, max_depth)
            otherp = other.get_position(visited, max_depth)
            if midp is not None and otherp is not None:
                self.position = Coordinate(
                    otherp.x + (midp.x - otherp.x)*2,
                    otherp.y + (midp.y - otherp.y)*2,
                )

        for fro in self.froms:
            if self.position:
                break
            p = fro.item.get_position(visited, max_depth)
            if p is not None:
                self.position = Coordinate(p.x + fro.dist.x, p.y + fro.dist.y)

        visited.remove(self.name)

        # if self.position is not None:
        #     print(f"Located {self.name}, depth={len(visited)}")
        # else:
        #     print(f"Nope {self.name}, depth={len(visited)}")
        return self.position

    def absorb(self, other: Item, reason: str) -> None:
        print(f"{self.name} is absorbing {other.name} due to {reason}")
        self.aliases.add(other.name)
        if self.position is None:
            self.position = other.position
        else:
            assert other.position is None or other.position == self.position

        self.betweens.extend(other.betweens)
        self.bookends.extend(other.bookends)
        self.froms.extend(other.froms)
    
    def replace_references(self, source: Item, dest: Item) -> None:
        for b in self.betweens:
            if b.items[0] is source:
                b.items = (dest, b.items[1])
            if b.items[1] is source:
                b.items = (b.items[0], dest)

        for b in self.bookends:
            if b.middle is source:
                b.middle = dest
            if b.other_end is source:
                b.other_end = dest

        for f in self.froms:
            if f.item is source:
                f.item = dest


class Day07(Day):
    def part1(self):
        items = self._parse()
        p = items["SHOVEL"].get_position(set(), 25)
        return f"{p.x},{p.y}"

    def part2(self):
        items = self._parse()
        for d in range(5, 11):
            found = sum(1 for item in items.values() if item.position is not None)
            print(f"{found=}, {d=}")
            for item in items.values():
                if item.position is not None:
                    for b in item.bookends:
                        if b.other_end.position is not None and b.middle.position is None:
                            b.middle.get_position(set(), d)
                    for r in item.froms:
                        if r.item.position is None:
                            r.item.get_position(set(), d)
                else:
                    item.get_position(set(), d//2)

        for it in range(15):
            print(f"RYDER: {it=}, {len(items)=}")

            between_map: dict[tuple[str, str], set[str]] = {}
            for item in items.values():
                for b in item.betweens:
                    bkey = tuple(sorted([b.items[0].name, b.items[1].name]))
                    if bkey not in between_map:
                        between_map[bkey] = set()
                    between_map[bkey].add(item.name)

            for bkey, i in between_map.items():
                if len(i) > 1:
                    x = sorted(i)
                    if x[0] not in items:
                        print(f"SKIPPING BETWEEN MERGE OF {x[0]} <- {x[1]} DUE TO MISSING DEST")
                    elif x[1] not in items:
                        print(f"SKIPPING BETWEEN MERGE OF {x[0]} <- {x[1]} DUE TO MISSING SOURCE")
                    else:
                        i1 = items[x[0]]
                        i2 = items[x[1]]
                        assert i1.name < i2.name
                        i1.absorb(i2, 'between')
                        self.replace_items(items, i2, i1)

            from_map: dict[tuple[str, int, int], set[str]] = {}
            for item in items.values():
                for f in item.froms:
                    fkey = (f.item.name, f.dist.x, f.dist.y)
                    if fkey not in from_map:
                        from_map[fkey] = set()
                    from_map[fkey].add(item.name)

            for fkey, i in from_map.items():
                if len(i) > 1:
                    x = sorted(i)
                    if x[0] not in items:
                        print(f"SKIPPING FROM MERGE OF {x[0]} <- {x[1]} DUE TO MISSING DEST")
                    elif x[1] not in items:
                        print(f"SKIPPING FROM MERGE OF {x[0]} <- {x[1]} DUE TO MISSING SOURCE")
                    else:
                        i1 = items[x[0]]
                        i2 = items[x[1]]
                        assert i1.name < i2.name
                        i1.absorb(i2, 'from')
                        self.replace_items(items, i2, i1)

            pos_map: dict[Coordinate, set[str]] = {}
            for item in items.values():
                if item.position:
                    if item.position not in pos_map:
                        pos_map[item.position] = set()
                    pos_map[item.position].add(item.name)

            for pkey, i in pos_map.items():
                if len(i) > 1:
                    x = sorted(i)
                    if x[0] not in items:
                        print(f"SKIPPING POS MERGE OF {x[0]} <- {x[1]} DUE TO MISSING DEST")
                    elif x[1] not in items:
                        print(f"SKIPPING POS MERGE OF {x[0]} <- {x[1]} DUE TO MISSING SOURCE")
                    else:
                        i1 = items[x[0]]
                        i2 = items[x[1]]
                        assert i1.name < i2.name
                        i1.absorb(i2, 'pos')
                        self.replace_items(items, i2, i1)

            d = it+1
            found = sum(1 for item in items.values() if item.position is not None)
            print(f"{found=}, {d=}")
            for item in items.values():
                if item.position is not None:
                    for b in item.bookends:
                        if b.other_end.position is not None and b.middle.position is None:
                            b.middle.get_position(set(), d)
                    for r in item.froms:
                        if r.item.position is None:
                            r.item.get_position(set(), d)
                else:
                    item.get_position(set(), d)


        p = items["X"].get_position(set(), 10)
        return f"{p.x},{p.y}"

    def replace_items(self, items: dict[str, Item], source: Item, dest: Item) -> None:
        items.pop(source.name)
        for item in items.values():
            item.replace_references(source, dest)

    def _parse(self) -> dict[str, Item]:
        items: dict[str, Item] = {}

        def get_item(name: str) -> Item:
            if name not in items:
                items[name] = Item(name=name)
            return items[name]

        for line in self.data_lines():
            """
            X is at 123,456 means that location X is at coordinates 123,456.
            Y is -2,+8 from X means that location Y's coordinates can be found by starting at location X and then going -2,+8 from there. (So, if X were at 123,456, then Y would be at 121,464.)
            Z is between X and Y means that location Z is exactly halfway between locations X and Y. (So, if X were at 123,456 and Y were at 121,464, then Z would be at 122,460.)
            """
            m_at = match(r'(\w+) is at ([\-+\d]+),([\-+\d]+)', line)
            m_from = match(r'(\w+) is ([\-+\d]+),([\-+\d]+) from (\w+)', line)
            m_between = match(r'(\w+) is between (\w+) and (\w+)', line)

            if m_at:
                name, x, y = m_at.groups()
                item = get_item(name)
                x = int(x)
                y = int(y)
                item.position = Coordinate(x, y)
            elif m_from:
                name, x, y, fro = m_from.groups()
                x = int(x)
                y = int(y)
                item = get_item(name)
                from_item = get_item(fro)

                item.froms.append(From(item=from_item, dist=Coordinate(x, y)))
                from_item.froms.append(From(item=item, dist=Coordinate(-x, -y)))
            elif m_between:
                name, fro, to = m_between.groups()
                item = get_item(name)
                from_item = get_item(fro)
                to_item = get_item(to)

                item.betweens.append(Between((from_item, to_item)))
                from_item.bookends.append(Bookend(middle=item, other_end=to_item))
                to_item.bookends.append(Bookend(middle=item, other_end=from_item))

        return items
