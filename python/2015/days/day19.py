from functools import lru_cache
from .day import Day
from collections import defaultdict, deque, Counter
import heapq


L_PAREN = 'Rn'
R_PAREN = 'Ar'
MIDDLE_Y = 'Y'
START_C = 'C'


class Machine:
    def __init__(self, lines: list[str]):
        self.remaps = defaultdict(list)
        self.medicine: str = ""
        self.parsed_remaps = defaultdict(list)
        reverse_remaps = {}
        for line in lines:
            if " => " in line:
                start, end = line.split(" => ")
                self.remaps[start].append(end)
                self.parsed_remaps[start].append(self.parse_molecule(end))
                assert end not in reverse_remaps
                reverse_remaps[end] = start
            elif line:
                self.medicine = line
                self.parsed_medicine = self.parse_molecule(line)
        self.reverse_remaps = {k: reverse_remaps[k]
                               for k in sorted(reverse_remaps.keys(), key=lambda x: -len(reverse_remaps[x]))}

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
    def static_atom_spacing(self, molecule: tuple[str, ...]) -> tuple[tuple[tuple[str, ...], ...], ...]:
        vals = []
        last_pos = 0
        for i, atom in enumerate(molecule):
            if atom in self.static_atoms():
                vals.append((molecule[last_pos:i], (atom,)))
                last_pos = i+1
        if last_pos < len(molecule):
            vals.append((molecule[last_pos:], ()))
        return tuple(vals)

    # used by part 2
    def steps_to_make_medicine(self) -> int:
        work_items = [(0, 0, ('e',), self.parsed_medicine)]
        max_steps = 0
        iterations = 0
        skipped_seen = 0
        skipped_fail = 0
        last_seen = set()
        seen = set()
        while work_items:
            _, steps, molecule, medicine_remaining = heapq.heappop(work_items)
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
                for replacement in self.parsed_remaps[atom]:
                    if i > 0 and 'C' in replacement:
                        continue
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
                        if next_molecule == medicine_remaining:
                            return steps + 1
                        else:
                            match_len = self.match_len(next_molecule)
                            heapq.heappush(work_items, (-match_len*5, steps+1, next_molecule, medicine_remaining))
                    else:
                        skipped_fail += 1
        return 0

    def match_len(self, molecule: tuple[str, ...]) -> int:
        l = 0
        for m, x in zip(reversed(molecule), reversed(self.parsed_medicine)):
            if m == x:
                l += 1
            else:
                break
        return l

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
        for (mol_chars, mol_atom), (med_chars, med_atom) in zip(reversed(molecule_spacing), reversed(medicine_spacing)):
            mol_space = len(mol_chars)
            med_space = len(med_chars)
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
            last_n = sum(len(ms[0]) + len(ms[1]) for ms in molecule_spacing[3:])
            if not self.molecule_endswith(self.parsed_medicine, molecule[-last_n:]):
                return False
        return True

    def print_interesting_info(self) -> None:
        static_atoms = self.static_atoms()
        print(f"{static_atoms=}")
        counter = Counter([a for a in self.parsed_medicine if a in static_atoms])
        print(f"{counter=}")
        medicine_spacing = self.static_atom_spacing(self.parsed_medicine)
        print(f"{medicine_spacing=}")
        med_len = sum(x[0] + len(x[1]) for x in medicine_spacing)
        print(f"{med_len=}, {len(self.parsed_medicine)=}")
        skip_lens = [x[0] for x in medicine_spacing]
        print(f"{sorted(skip_lens)=}")
        print(f"{self.static_atom_spacing(('H', 'O', 'H'))=}")
        print(f"{self.static_atom_spacing(('H', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('Ar', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('O', 'Ar', 'Y', 'H'))=}")
        print(f"{self.static_atom_spacing(('O', 'Ar', 'Y', 'H', 'Y'))=}")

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

    def do_part_2_reverse(self) -> int:
        work_items = [(0, 0, self.medicine)]
        iterations = 0
        while work_items:
            steps, statics_eliminated, molecule = heapq.heappop(work_items)
            iterations += 1
            if molecule == ('e',):
                return steps
            if iterations % 1000 == 0:
                print(f"{iterations=}, {steps=}, {statics_eliminated=}, {len(molecule)=}")
            for k, v in self.reverse_remaps.items():
                idx = molecule.find(k)
                while idx >= 0:
                    next_molecule = molecule[:idx] + v + molecule[idx+len(k):]
                    next_eliminated = statics_eliminated - sum(1 for x in self.parse_molecule(k) if x in self.static_atoms())
                    next_steps = steps + 1
                    heapq.heappush(work_items, (next_steps, next_eliminated, next_molecule))
                    idx = molecule.find(k, idx+1)
        return 0

class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.calibration())

    def part2(self) -> str:
        machine = Machine(self.data_lines())
        change_count = 0
        for atom in machine.parsed_medicine:
            if atom == MIDDLE_Y:
                change_count -= 1
            elif atom not in (START_C, L_PAREN, R_PAREN):
                change_count += 1
        return str(change_count)