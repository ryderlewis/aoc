from .day import Day
from collections import namedtuple
from dataclasses import dataclass


Coord = namedtuple('Coord', ('row', 'col'))


@dataclass(frozen=True)
class Neighbors:
    up: Coord | None
    down: Coord | None
    left: Coord | None
    right: Coord | None

    def all(self) -> list[Coord]:
        return [c for c in [self.up, self.down, self.left, self.right] if c is not None]


@dataclass
class Board:
    grid: list[str]
    rows: int
    cols: int
    solved: list[list[str]] | None = None

    @staticmethod
    def from_lines(lines: list[str]) -> Board:
        return Board(grid=lines, rows=len(lines), cols=len(lines[0]))

    def solve(self) -> None:
        self.solved = [list(g) for g in self.grid]

        to_solve = {Coord(row=r, col=c) for r in range(self.rows) for c in range(self.cols)}
        while to_solve:
            coord = to_solve.pop()
            s = self._get(coord)
            if s != '.':
                continue

            neighbors = self._neighbors(coord)
            new_s = self._solve_coord(neighbors)
            if new_s is not None:
                self._set(coord, new_s)
                to_solve.update({c for c in neighbors.all() if self._get(c) == '.'})

    def score(self) -> int:
        to_score = {Coord(row=r, col=c) for r in range(self.rows) for c in range(self.cols)}
        s = 0
        while to_score:
            coord = to_score.pop()
            factor = 1 + coord.row + 1000*coord.col

            match self._get(coord):
                case '|':
                    s += 2 * factor
                case '-':
                    s += 3 * factor
                case 'F':
                    s += 5 * factor
                case '7':
                    s += 7 * factor
                case 'L':
                    s += 11 * factor
                case 'J':
                    s += 13 * factor

        return s

    def _solve_coord(self, neighbors: Neighbors) -> str | None:
        left = self._get(neighbors.left) or '#'
        right = self._get(neighbors.right) or '#'
        up = self._get(neighbors.up) or '#'
        down = self._get(neighbors.down) or '#'

        can_left = left in '.-FL'
        can_right = right in '.-7J'
        can_up = up in '.|7F'
        can_down = down in '.|JL'

        must_left = left in '-FL'
        must_right = right in '-7J'
        must_up = up in '|7F'
        must_down = down in '|JL'

        must_ct = sum(1 for b in [must_left, must_right, must_up, must_down] if b)
        if must_ct == 2:
            can_left = must_left
            can_right = must_right
            can_up = must_up
            can_down = must_down

        can_ct = sum(1 for b in [can_left, can_right, can_up, can_down] if b)
        if can_ct != 2:
            return None

        if can_left:
            if can_right:  # left and right
                return '-'
            elif can_up:  # left and up
                return 'J'
            else:
                return '7'  # left and down
        elif can_right:
            if can_up:
                return 'L'  # right and up
            else:
                return 'F'  # right and down
        else:
            return '|'  # up and down


    def _neighbors(self, coord: Coord) -> Neighbors:
        up, down, left, right = None, None, None, None
        if coord.col > 0:
            left = Coord(row=coord.row, col=coord.col-1)
        if coord.col < self.cols - 1:
            right = Coord(row=coord.row, col=coord.col+1)
        if coord.row > 0:
            up = Coord(row=coord.row-1, col=coord.col)
        if coord.row < self.rows - 1:
            down = Coord(row=coord.row+1, col=coord.col)
        return Neighbors(up=up, down=down, left=left, right=right)

    def _get(self, coord: Coord|None) -> str|None:
        if coord is None:
            return None
        return self.solved[coord.row][coord.col]

    def _set(self, coord: Coord, val: str) -> None:
        self.solved[coord.row][coord.col] = val

    def __str__(self) -> str:
        return '\n'.join(''.join(r) for r in self.solved)

class Day09(Day):
    def part1(self):
        board = Board.from_lines(self.data_lines())
        board.solve()
        return board.score()

    def part2(self):
        board = Board.from_lines(self.data_lines())
        board.solve()
        print()
        print(str(board))
        print()
        return board.score()