from .day import Day
from collections import deque
from dataclasses import dataclass
from itertools import combinations
import re


@dataclass(frozen=True)
class Node:
    x: int
    y: int
    size: int
    used: int
    avail: int
    has_goal_data: bool = False

    def with_goal_data(self) -> "Node":
        return Node(
            x=self.x,
            y=self.y,
            size=self.size,
            used=self.used,
            avail=self.avail,
            has_goal_data=True,
        )

    def can_transfer(self, other: "Node", *, adjacent_only: bool = True) -> bool:
        if 0 < self.used <= other.avail:
            if adjacent_only:
                return ((self.x == other.x and abs(self.y - other.y) == 1)
                        or (self.y == other.y and abs(self.x - other.x) == 1))
            else:
                return True
        return False

    def transfer_data(self, other: "Node") -> tuple["Node", "Node"]:
        assert self.can_transfer(other)
        new_self = Node(
            x=self.x,
            y=self.y,
            size=self.size,
            used=0,
            avail=self.size,
            has_goal_data=False,
        )
        new_other = Node(
            x=other.x,
            y=other.y,
            size=other.size,
            used=other.used + self.used,
            avail=other.avail - self.used,
            has_goal_data=self.has_goal_data,
        )
        return new_self, new_other


class Day22(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        nodes = self.parse()
        count = 0
        for a, b in combinations(nodes, 2):
            if (a.x, a.y) == (b.x, b.y):
                print(f"Same: {a=}, {b=}")
            if a.can_transfer(b, adjacent_only=False) or b.can_transfer(a, adjacent_only=False):
                count += 1
        return str(count)

    def part2(self) -> str:
        nodes = self.parse()
        ndict = {(n.x, n.y): n for n in nodes}
        cols = max(n.x for n in nodes) + 1
        rows = max(n.y for n in nodes) + 1
        assert len(ndict) == rows * cols
        assert all((x, y) in ndict for x in range(cols) for y in range(rows))
        used_max = max(n.used for n in nodes)
        size_max = max(n.size for n in nodes)
        used_len = len(str(used_max))
        size_len = len(str(size_max))

        for y in range(rows):
            for x in range(cols):
                node = ndict[(x, y)]
                if x > 0:
                    print(f" ", end='')
                print(f"{node.used:{used_len}d}/{node.size:{size_len}d}", end='')
            print()
            """
            ultimately, this was just a maze problem that was easily traced by hand once it was
            obvious where the huge data spots were (basically a wall in the maze).
            """

        """
        grid_state = [n for n in nodes]
        for n in nodes:
            if n.y == 0 and n.x == cols - 1:
                n = n.with_goal_data()
            grid_state[n.y * cols + n.x] = n
        assert grid_state[cols-1].has_goal_data
        assert not grid_state[0].has_goal_data

        # at this point, grid_state contains all the nodes on the board,
        # go ahead and do a BFS to figure out the quickest path to getting
        # the goal data to position 0.
        work_items = deque([(0, grid_state)])
        seen = {tuple(-n.used if n.has_goal_data else n.used for n in grid_state)}
        last_seen = set()
        iterations = 0
        max_steps = 0
        closest = cols-1
        skipped = 0
        while work_items:
            steps, grid_state = work_items.popleft()
            iterations += 1
            if max_steps != steps or iterations % 10_000 == 0:
                max_steps = steps
                if steps > 1:
                    return "boo"
                goal_node = next((n for n in grid_state if n.has_goal_data), None)
                print(f"{iterations=}, {steps=}, {skipped=}, {closest=}, {len(work_items)=}, {len(seen)=}, {goal_node=}")
            for i, target_node in enumerate(grid_state):
                for offset in (-cols, -1, 1, cols):
                    if 0 <= i + offset < len(grid_state):
                        source_node = grid_state[i + offset]
                        if source_node.can_transfer(target_node):
                            new_state = list(grid_state)
                            new_source, new_target = source_node.transfer_data(target_node)
                            if steps <= 1:
                                print(f"XFER: {source_node} -> {target_node}")
                                print(f" NOW: {new_source} -> {new_target}")
                            if new_target.has_goal_data:
                                closest = min(closest, new_target.x + new_target.y)
                                if closest == 0:
                                    return str(steps+1)
                            new_state[i] = new_target
                            new_state[i + offset] = new_source
                            new_seen = tuple(-n.used if n.has_goal_data else n.used for n in new_state)
                            if new_seen not in seen and new_seen not in last_seen:
                                seen.add(new_seen)
                                if len(seen) >= 256_000:
                                    seen, last_seen = set(), seen
                                work_items.append((steps+1, new_state))
                            else:
                                skipped += 1
        """
        return ""

    def parse(self) -> list[Node]:
        ret = []
        for line in self.data_lines():
            if line.startswith('root@') or line.startswith('Filesystem'):
                continue
            if m := re.match(r'/dev/grid/node-x(\d+)-y(\d+)\s+(\d+)T\s+(\d+)T\s+(\d+)T\s+\d+%', line):
                # x, y, size, used, avail = map(int, m.groups())
                ret.append(Node(*map(int, m.groups())))
            else:
                raise RuntimeError(line)
        return ret
