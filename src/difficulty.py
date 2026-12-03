"""How hard each level is: speeds, and how soon the ghosts start chasing.

Every value moves by the same step from one level to the next, up to
level 10; from there on, every level is as hard as level 10. The levels
are counted from 0 here (0 = level 1), like Gameplay.level_index.
"""
LAST_STEP = 9  # level 10: the difficulty stops rising there

PLAYER_START_SPEED = 3.0  # Pac-Man's speed on level 1, in cells per second
PLAYER_SPEED_STEP = 0.15  # added on each following level
GHOST_START_RATIO = 0.75  # ghost speed / Pac-Man's speed on level 1
GHOST_RATIO_STEP = 0.02  # added on each following level
CHASE_START_DELAY = 3.0  # seconds between two ghosts chasing, on level 1
CHASE_DELAY_STEP = 0.25  # taken off on each following level


def _step(level: int) -> int:
    """Return how many steps harder than level 1 the level is."""
    return min(level, LAST_STEP)


def player_speed(level: int) -> float:
    """Return Pac-Man's speed on the level, in cells per second."""
    return PLAYER_START_SPEED + PLAYER_SPEED_STEP * _step(level)


def ghost_speed(level: int) -> float:
    """Return the ghosts' speed on the level, in cells per second.

    The ghosts get faster with Pac-Man, and closer to its speed: 75 % of
    it on level 1, 93 % on level 10.
    """
    ratio = GHOST_START_RATIO + GHOST_RATIO_STEP * _step(level)
    return player_speed(level) * ratio


def chase_delay(level: int) -> float:
    """Return the seconds between two ghosts starting to chase Pac-Man.

    At the start of the level and after each lost life, ghost number k
    (Blinky 1, Pinky 2, Inky 3, Clyde 4) patrols around its corner for k
    times this delay before chasing.
    """
    return CHASE_START_DELAY - CHASE_DELAY_STEP * _step(level)
