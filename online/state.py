from ..game import CAMELS, STAGES


def serialize(game, seat=None):
    race = game._game
    if race is None:
        return {'phase': 'waiting'}
    return {
        'game': game.GAME_ID, 'stage': race.stage, 'stages': STAGES,
        'phase': 'finished' if len(race.history) == STAGES else 'predict',
        'current_idx': game.current, 'camels': CAMELS,
        'players': [dict(player, ready=idx in race.picks) for idx, player in enumerate(race.players)],
        'my_pick': race.picks.get(seat) if type(seat) is int else None,
        'history': [{key: value for key, value in leg.items() if key != 'moves'} for leg in race.history],
        'moves': race.history[-1]['moves'] if race.history else [],
        'start': race.history[-2]['moves'][-1]['track'] if len(race.history) > 1 else {},
    }