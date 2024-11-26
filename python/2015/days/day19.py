from functools import lru_cache
from .day import Day
from collections import defaultdict, deque
from dataclasses import dataclass
import heapq


@dataclass(frozen=True)
class Squeeze:
    offset: int
    bleed_left: bool
    bleed_right: bool
    left_atoms: tuple[str, ...]
    right_atoms: tuple[str, ...]
    middle_atoms: tuple[str, ...]


class Machine:
    def __init__(self, lines: list[str]):
        self.remaps = defaultdict(list)
        self.medicine: str = ""
        self.parsed_remaps = defaultdict(list)
        self.squeezes: list[Squeeze] = []
        for line in lines:
            if " => " in line:
                start, end = line.split(" => ")
                self.remaps[start].append(end)
                self.parsed_remaps[start].append(self.parse_molecule(end))
            elif line:
                self.medicine = line
                self.parsed_medicine = self.parse_molecule(line)
        self._populate_squeezes()

    # used by part 1
    def calibration(self) -> int:
        return len(self.mutations(self.medicine, self.remaps))

    # used by part 1
    @staticmethod
    def mutations(molecule: str, remaps: dict[str, list[str]]) -> set[str]:
        transforms = set()
        range_max = len(molecule)
        for i in range(range_max):
            for k, vals in remaps.items():
                if molecule[i:].startswith(k):
                    end_part = molecule[i+len(k):]
                    for v in vals:
                        if end_part and v.endswith('Ar'):
                            continue
                        transforms.add(molecule[:i] + v + end_part)
        return transforms

    # used by part 2
    @staticmethod
    def parse_molecule(molecule: str) -> tuple[str, ...]:
        atoms = []
        i = 0
        while i < len(molecule):
            j = 1
            while i+j < len(molecule) and molecule[i+j].islower():
                j += 1
            atoms.append(molecule[i:i+j])
            i += j
        return tuple(atoms)

    # used by part 2
    @lru_cache
    def static_atoms(self) -> set[str]:
        found_in_replacement = set()
        for vals in self.remaps.values():
            for val in vals:
                for atom in self.parse_molecule(val):
                    found_in_replacement.add(atom)
        return found_in_replacement - set(self.remaps)

    @lru_cache(maxsize=256_000)
    def static_atom_positions(self, molecule: tuple[str, ...]) -> dict[str, tuple[int, ...]]:
        d = defaultdict(list)
        for i, atom in enumerate(molecule):
            if atom in self.static_atoms():
                d[atom].append(i)
        return {k: tuple(v) for k, v in d.items()}

    @lru_cache(maxsize=256_000)
    def static_atom_spacing(self, molecule: tuple[str, ...]) -> tuple[tuple[int, tuple[str, ...]], ...]:
        vals = []
        last_pos = 0
        for i, atom in enumerate(molecule):
            if atom in self.static_atoms():
                dist = i - last_pos
                if dist == 0 and vals:
                    vals[-1] = (vals[-1][0], vals[-1][1] + (atom,))
                else:
                    vals.append((dist, (atom,)))
                last_pos = i+1
        if last_pos < len(molecule):
            vals.append((len(molecule)-last_pos, ()))
        return tuple(vals)

    # used by part 2
    def steps_to_make_medicine(self) -> int:
        work_items = deque([(0, ('e',))])
        max_steps = 0
        iterations = 0
        skipped_seen = 0
        skipped_fail = 0
        last_seen = set()
        seen = set()
        while work_items:
            steps, molecule = work_items.popleft()
            iterations += 1
            if steps != max_steps or iterations % 100_000 == 0:
                max_steps = steps
                squeezed_molecule = ''.join(molecule)
                match_len = 0
                while match_len < len(squeezed_molecule) and squeezed_molecule[-match_len-1] == self.medicine[-match_len-1]:
                    match_len += 1
                matching, non_matching = squeezed_molecule[-match_len:], squeezed_molecule[:-match_len]
                print(f"{max_steps=}, {iterations=}, {skipped_seen=}, {skipped_fail=}, {matching=}, {non_matching=}")
            for i, atom in enumerate(molecule):
                if atom == self.parsed_medicine[i-len(molecule)]:
                    continue
                for replacement in self.parsed_remaps[atom]:
                    next_molecule = molecule[:i] + replacement + molecule[i+1:]
                    if next_molecule in seen or next_molecule in last_seen:
                        skipped_seen += 1
                        continue
                    else:
                        seen.add(next_molecule)
                        if len(seen) > 256_000:
                            last_seen = seen
                            seen = set()

                    if self.could_be_medicine(next_molecule):
                        if next_molecule == self.parsed_medicine:
                            return steps + 1
                        else:
                            work_items.append((steps+1, next_molecule))
                    else:
                        skipped_fail += 1
        return 0

    # used by part 2
    @lru_cache(maxsize=256_000)
    def could_be_medicine(self, molecule: tuple[str, ...]) -> bool:
        """
        checks if `molecule` could possibly be self.medicine. It does this by
        looking at the order and position of the static atoms in `molecule`, as
        well as the static atoms in `self.medicine`. Note that the relative order
        of the static atoms must match, and the distance between them cannot
        exceed the distance between them in `self.medicine`. This is done from
        the end of the medicine molecule, filling to the left.
        """
        if len(molecule) > len(self.parsed_medicine):
            return False
        medicine_spacing = self.static_atom_spacing(self.parsed_medicine)
        molecule_spacing = self.static_atom_spacing(molecule)
        for (mol_space, mol_atom), (med_space, med_atom) in zip(reversed(molecule_spacing), reversed(medicine_spacing)):
            if len(mol_atom) == 0:
                if mol_space > med_space + len(med_atom):
                    return False
                if len(molecule_spacing) > 1:
                    return False
            elif mol_atom != med_atom:
                return False
            elif mol_space > med_space + 1:
                return False
        # make sure all but the first 2 molecule sections are exact matches
        if len(molecule_spacing) > 3:
            last_n = sum(ms[0] + len(ms[1]) for ms in molecule_spacing[3:])
            if not self.molecule_endswith(self.parsed_medicine, molecule[-last_n:]):
                return False
        return True

    def _populate_squeezes(self) -> None:
        medicine_spacing = self.static_atom_spacing(self.parsed_medicine)
        self.squeezes = []
        offset = 0
        for i, m in enumerate(medicine_spacing):
            if i > 0:
                squeeze = Squeeze(
                    offset = offset,
                    bleed_left = i > 1,
                    bleed_right = i < len(medicine_spacing) - 1,
                    left_atoms = medicine_spacing[i-1][1],
                    right_atoms = m[1],
                    middle_atoms = self.parsed_medicine[offset:offset+m[0]],
                )
                self.squeezes.append(squeeze)
            offset += m[0] + len(m[1])

    def print_interesting_info(self) -> None:
        static_atoms = self.static_atoms()
        print(f"{static_atoms=}")
        medicine_spacing = self.static_atom_spacing(self.parsed_medicine)
        print(f"{medicine_spacing=}")
        med_len = sum(x[0] + len(x[1]) for x in medicine_spacing)
        print(f"{med_len=}, {len(self.parsed_medicine)=}")
        skip_lens = [x[0] for x in medicine_spacing]
        print(f"{sorted(skip_lens)=}")
        for squeeze in self.squeezes:
            print(f"{squeeze=}")
        print(f"{self.static_atom_spacing(('H', 'O', 'H'))=}")
        print(f"{self.static_atom_spacing(('H', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('Ar', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('O', 'Ar', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('O', 'Ar', 'Y', 'H', 'Y'))=}")
        print([s for s in self.squeezes if s.left_atoms == s.right_atoms])

    def do_part_2(self) -> int:
        # try different starting points for the starting molecule
        min_steps = None
        for i in range(len(self.squeezes)):
            length = self.length_from_squeezes(i)
            if length is not None:
                if min_steps is None:
                    min_steps = length
                else:
                    min_steps = min(length, min_steps)
            print(f"length_from_squeezes({i})={length}. {min_steps=}")
        return min_steps

    def length_from_squeezes(self, squeeze_index: int) -> int | None:
        # start at the current index, then fill left followed by fill right
        steps, left, right = self.steps_for_squeeze(self.squeezes[squeeze_index], ('e',), True, True)
        if steps is None:
            return None
        for i in range(squeeze_index-1, -1, -1):
            s, left, _ = self.steps_for_squeeze(self.squeezes[i], left, True, False)
            if s is None:
                return None
            steps += s
        for i in range(squeeze_index+1, len(self.squeezes)):
            s, _, right = self.steps_for_squeeze(self.squeezes[i], right, False, True)
            if s is None:
                return None
            steps += s
        return steps

    @lru_cache(maxsize=None)
    def steps_for_squeeze(
        self,
        squeeze: Squeeze,
        starting: tuple[str, ...],
        go_left: bool,
        go_right: bool
    ) -> tuple[int | None, tuple[str, ...], tuple[str, ...]]:
        static_atoms = self.static_atoms()
        if len(starting) > len(squeeze.middle_atoms):
            return None, (), ()
        seen = {starting}
        work_items = deque([(0, starting)])
        while work_items:
            steps, molecule = work_items.popleft()
            static_spacing = self.static_atom_spacing(molecule)
            for i, m in enumerate(molecule):
                # TODO(ryder) HERE HERE
                pass

    @staticmethod
    def molecule_contains(tuple2: tuple[str, ...], tuple1: tuple[str, ...]) -> bool:
        """
        Returns True if tuple1 is contained as a subsequence of tuple2
        """
        if not tuple1:
            return False
        if len(tuple1) == 1:
            return tuple1[0] in tuple2
        return any(tuple2[i:i+len(tuple1)] == tuple1 for i in range(len(tuple2) - len(tuple1) + 1))

    @staticmethod
    def molecule_startswith(tuple2: tuple[str, ...], tuple1: tuple[str, ...]) -> bool:
        """
        Returns True if tuple2 starts with the sequence tuple1
        """
        if not tuple1:
            return False
        return tuple2[:len(tuple1)] == tuple1

    @staticmethod
    def molecule_endswith(tuple2: tuple[str, ...], tuple1: tuple[str, ...]) -> bool:
        """
        Returns True if tuple2 ends with the sequence tuple1
        """
        if not tuple1:
            return False
        return tuple2[-len(tuple1):] == tuple1

class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.calibration())

    def part2(self) -> str:
        machine = Machine(self.data_lines())
        # machine.print_interesting_info()
        return str(machine.steps_to_make_medicine())
        # return str(machine.do_part_2())
