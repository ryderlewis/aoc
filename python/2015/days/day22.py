from .day import Day
from collections import namedtuple
import heapq


Player = namedtuple('Player', ('hit_points', 'damage', 'mana'))
GameState = namedtuple('GameState', ('total_mana', 'player', 'boss', 'turn', 'effects'))


class Spell:
    def __init__(self, name: str, cost: int, damage: int = 0, armor: int = 0,
                 heal: int = 0, mana: int = 0, effect: int = 0):
        self.name = name
        self.cost = cost
        self.damage = damage
        self.armor = armor
        self.heal = heal
        self.mana = mana
        self.effect = effect

    @staticmethod
    def spells() -> list["Spell"]:
        return [
            Spell("Magic Missile", 53, damage=4),
            Spell("Drain", 73, damage=2, heal=2),
            Spell("Shield", 113, armor=7, effect=6),
            Spell("Poison", 173, damage=3, effect=6),
            Spell("Recharge", 229, mana=101, effect=5),
        ]


class Day22(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        return str(self.min_mana())

    def part2(self) -> str:
        return str(self.min_mana(loss_per_turn=1))

    def min_mana(self, loss_per_turn: int = 0) -> int:
        boss = self.parse_boss()
        player = Player(hit_points=50, damage=0, mana=500)
        spells = Spell.spells()

        states = [GameState(0, player, boss, 'p', effects={})]
        while states:
            state: GameState = heapq.heappop(states)

            # apply any effects
            next_player: Player = state.player
            if loss_per_turn and state.turn == 'p':
                next_player = next_player._replace(hit_points=next_player.hit_points - loss_per_turn)
                if next_player.hit_points <= 0:
                    continue

            next_boss: Player = state.boss
            effects = list(state.effects.keys())
            next_effects = {k: v-1 for k, v in state.effects.items() if v > 1}

            # go ahead and apply damage effects now
            damage_effect = sum(e.damage for e in effects)
            if damage_effect:
                next_boss = next_boss._replace(hit_points=next_boss.hit_points-damage_effect)

            if next_boss.hit_points <= 0:
                # we can safely return now, since no more mana was spent to kill the boss
                return state.total_mana

            # go ahead and apply mana effects now
            mana_effect = sum(e.mana for e in effects)
            if mana_effect:
                next_player = next_player._replace(mana=next_player.mana+mana_effect)

            if state.turn == 'p':
                # player's turn - try all the spells
                for spell in spells:
                    if spell.cost > next_player.mana:
                        continue
                    if spell.effect:
                        if spell not in next_effects:
                            eff = {spell: spell.effect}
                            eff.update(next_effects)
                            heapq.heappush(states, GameState(
                                total_mana=state.total_mana + spell.cost,
                                player=next_player._replace(mana=next_player.mana-spell.cost),
                                boss=next_boss,
                                turn='b',
                                effects=eff,
                            ))
                    else:
                        p, b = next_player, next_boss
                        if spell.heal:
                            p = p._replace(hit_points=p.hit_points + spell.heal)
                        if spell.damage:
                            b = b._replace(hit_points=b.hit_points - spell.damage)
                        heapq.heappush(states, GameState(
                            total_mana=state.total_mana + spell.cost,
                            player=p._replace(mana=p.mana-spell.cost),
                            boss=b,
                            turn='b',
                            effects=next_effects.copy(),
                        ))
            else:
                # boss's turn
                armor_effect = sum(e.armor for e in effects)
                damage = max(1, boss.damage - armor_effect)
                next_player = next_player._replace(hit_points=next_player.hit_points - damage)
                if next_player.hit_points > 0:
                    heapq.heappush(states, GameState(
                        total_mana=state.total_mana,
                        player=next_player,
                        boss=next_boss,
                        turn='p',
                        effects=next_effects.copy(),
                    ))

    def parse_boss(self) -> Player:
        hp, d = 0, 0
        for line in self.data_lines():
            label, val = line.split(': ')
            val = int(val)
            if label.startswith('Hit'):
                hp = val
            elif label.startswith('Dam'):
                d = val
        return Player(hit_points=hp, damage=d, mana=0)
