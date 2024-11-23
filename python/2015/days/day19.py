from .day import Day
from collections import defaultdict, deque


class Machine:
    def __init__(self, lines: list[str]):
        self.remaps = defaultdict(list)
        self.reverse_remaps = defaultdict(list)
        self.medicine: str = ""
        for line in lines:
            if " => " in line:
                start, end = line.split(" => ")
                self.remaps[start].append(end)
                self.reverse_remaps[end].append(start)
            elif line:
                self.medicine = line

    def calibration(self) -> int:
        return len(self.mutations(self.medicine, self.remaps))

    @staticmethod
    def mutations(molecule: str, remaps: dict[str, list[str]], preserve_ar: bool = False) -> set[str]:
        transforms = set()
        range_max = len(molecule)
        if preserve_ar:
            if (ar_index := molecule.find('Ar')) >= 0:
                range_max = ar_index
        for i in range(range_max):
            for k, vals in remaps.items():
                if molecule[i:].startswith(k):
                    for v in vals:
                        transforms.add(molecule[:i] + v + molecule[i+len(k):])
        return transforms

    def steps_to_make_medicine(self) -> int:
        molecules = deque([('e', 0)])
        seen = set()
        max_steps = 0
        while molecules:
            molecule, steps = molecules.popleft()
            if steps != max_steps:
                print(f"{steps=}, {len(molecules)=}, {molecule=}")
                max_steps = steps
            if molecule == self.medicine:
                return steps
            for mutation in self.mutations(molecule, self.remaps, True):
                if len(mutation) <= len(self.medicine) and mutation not in seen:
                    # see if this is valid. Keep anything after 'Ar' static to help break the problem
                    # into small, solvable (in reasonable time) steps.
                    ar_index = mutation.find('Ar')
                    if ar_index >= 0 and not self.medicine.endswith(mutation[ar_index:]):
                        continue
                    if ar_index > 30 or (ar_index < 0 and len(mutation) > 30):
                        continue
                    seen.add(mutation)
                    molecules.append((mutation, steps + 1))
        return -1

class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.calibration())

    def part2(self) -> str:
        machine = Machine(self.data_lines())
        parts = machine.medicine.split('Ar')
        print(max(len(p) for p in parts))
        return ""
        for mutation in machine.mutations('BAr_XX_BAr_XX_B', machine.remaps, True):
            print(mutation)
        return str(machine.steps_to_make_medicine())
