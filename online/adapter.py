from framework.core import AbstractGame
from ..game import Rally, STAGES
from .state import serialize


class CamelRallyGame(AbstractGame):
    GAME_ID = 'camel_rally'
    GAME_NAME = '驼铃拉力赛'
    MIN_PLAYERS = 2
    MAX_PLAYERS = 6

    def __init__(self):
        self._game = None
        self.current = None
        self.humans = []

    def setup(self, player_names, human_flags):
        self.humans = list(human_flags)
        self._game = Rally(player_names)

    def run(self):
        race = self._game
        for stage in range(1, STAGES + 1):
            race.stage = stage
            self.bridge.log(f'第 {stage} 段预测开始', 'header')
            for seat, human in enumerate(self.humans):
                self.current = seat
                choice = None
                if human:
                    self.bridge.broadcast_state()
                    choice = self.bridge.ask(seat, 'predict', {'stage': stage})
                race.predict(seat, choice)
            race.race()
            self.bridge.log(f"第 {stage} 段：{'、'.join(race.order())}")
        self.current = None
        self.bridge.broadcast_state()
        rankings = sorted(race.players, key=lambda player: -player['score'])
        self.bridge.broadcast_game_over({'rankings': rankings})

    def get_state(self):
        return serialize(self)

    def get_state_for_player(self, player_idx):
        return serialize(self, player_idx)

    def on_player_disconnected(self, player_idx):
        if 0 <= player_idx < len(self.humans):
            self.humans[player_idx] = False