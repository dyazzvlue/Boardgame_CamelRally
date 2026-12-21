from random import Random


CAMELS = ('赤霞', '碧泉', '金穗', '蓝靛')
STAGES = 4


class Rally:
    def __init__(self, names):
        self.random = Random()
        self.stage = 1
        self.players = [dict(name=name, score=0, wind=True) for name in names]
        self.track = {}
        self.picks = {}
        self.history = []

    def move(self, camel, distance):
        start = next((pos for pos, stack in self.track.items() if camel in stack), 0)
        stack = self.track.get(start, [camel])
        split = stack.index(camel)
        riders = stack[split:]
        if split:
            self.track[start] = stack[:split]
        else:
            self.track.pop(start, None)
        self.track.setdefault(start + distance, []).extend(riders)
        return riders

    def order(self):
        return [camel for pos in sorted(self.track, reverse=True) for camel in reversed(self.track[pos])]

    def predict(self, seat, choice):
        player = self.players[seat]
        camel = choice.get('camel') if isinstance(choice, dict) else None
        if camel not in CAMELS:
            leaders = self.order()[:2] or CAMELS
            camel = self.random.choice(leaders)
            wind = self.random.randint(self.stage, STAGES) == STAGES
        else:
            wind = choice.get('wind') is True
        self.picks[seat] = dict(camel=camel, wind=wind and player['wind'])

    def race(self):
        boosts = set()
        for seat, pick in self.picks.items():
            if pick['wind']:
                boosts.add(pick['camel'])
                self.players[seat]['wind'] = False
        moves = []
        for camel in self.random.sample(CAMELS, len(CAMELS)):
            roll = self.random.randint(1, 3)
            wind = camel in boosts
            riders = self.move(camel, roll + int(wind))
            moves.append(dict(camel=camel, roll=roll, wind=wind, riders=riders,
                              track={pos: stack[:] for pos, stack in self.track.items()}))
        order = self.order()
        results = []
        for seat, player in enumerate(self.players):
            pick = self.picks[seat]
            points = (4, 2, 0, 0)[order.index(pick['camel'])]
            if points and sum(other['camel'] == pick['camel'] for other in self.picks.values()) == 1:
                points += 1
            player['score'] += points
            results.append({**pick, 'points': points})
        self.history.append(dict(stage=self.stage, order=order, results=results, moves=moves))
        self.picks.clear()