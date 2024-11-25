from functools import lru_cache
from .day import Day
from collections import defaultdict, deque


class Machine:
    def __init__(self, lines: list[str]):
        self.remaps = defaultdict(list)
        self.medicine: str = ""
        self.parsed_remaps = defaultdict(list)
        for line in lines:
            if " => " in line:
                start, end = line.split(" => ")
                self.remaps[start].append(end)
                self.parsed_remaps[start].append(self.parse_molecule(end))
            elif line:
                self.medicine = line
                self.parsed_medicine = self.parse_molecule(line)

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
                print(f"{max_steps=}, {iterations=}, {skipped_seen=}, {skipped_fail=} {molecule=}")
            for i, atom in enumerate(molecule):
                if atom == self.parsed_medicine[i]:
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
        exceed the distance between them in `self.medicine`.
        """
        if len(molecule) > 5 and molecule[-1] in self.static_atoms() and molecule != self.parsed_medicine:
            return False
        if len(molecule) > 20 and molecule[0] != self.parsed_medicine[0]:
            return False
        if len(molecule) > len(self.parsed_medicine):
            return False
        medicine_spacing = self.static_atom_spacing(self.parsed_medicine)
        molecule_spacing = self.static_atom_spacing(molecule)
        if len(molecule_spacing) > len(medicine_spacing):
            return False
        for (mol_space, mol_atom) in molecule_spacing:
            med_space = 0
            while medicine_spacing and medicine_spacing[0][1] != mol_atom:
                med_space += medicine_spacing[0][0] + len(medicine_spacing[0][1])
                medicine_spacing = medicine_spacing[1:]
            if not medicine_spacing:
                return False
            if medicine_spacing[0][0] + med_space < mol_space:
                return False
            medicine_spacing = medicine_spacing[1:]
        return True


class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.calibration())

    def part2(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.steps_to_make_medicine())
