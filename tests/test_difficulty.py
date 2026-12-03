"""Tests for src/difficulty.py: how the levels get harder."""
import pytest

from src.difficulty import (LAST_STEP, chase_delay, ghost_speed,
                            player_speed)

HARDENING = range(LAST_STEP + 1)  # levels 1 to 10


def test_level_1_values() -> None:
    """Level 1: Pac-Man at 3 cells/s, ghosts at 75 % of it, 3 s apart."""
    assert player_speed(0) == pytest.approx(3.0)
    assert ghost_speed(0) == pytest.approx(2.25)
    assert chase_delay(0) == pytest.approx(3.0)


def test_every_level_is_harder_up_to_level_10() -> None:
    """Faster, ghosts closer to Pac-Man's speed, chasing sooner."""
    for level in HARDENING[1:]:
        assert player_speed(level) > player_speed(level - 1)
        assert (ghost_speed(level) / player_speed(level)
                > ghost_speed(level - 1) / player_speed(level - 1))
        assert chase_delay(level) < chase_delay(level - 1)


def test_level_10_values() -> None:
    """Level 10: 4.35 cells/s, ghosts at 93 % of it, 0.75 s apart."""
    assert player_speed(LAST_STEP) == pytest.approx(4.35)
    assert ghost_speed(LAST_STEP) == pytest.approx(4.35 * 0.93)
    assert chase_delay(LAST_STEP) == pytest.approx(0.75)


@pytest.mark.parametrize("level", [LAST_STEP + 1, 20, 100])
def test_levels_after_10_stay_as_hard_as_level_10(level: int) -> None:
    """With more than 10 levels in the config, the difficulty stops."""
    assert player_speed(level) == player_speed(LAST_STEP)
    assert ghost_speed(level) == ghost_speed(LAST_STEP)
    assert chase_delay(level) == chase_delay(LAST_STEP)


@pytest.mark.parametrize("level", range(20))
def test_ghosts_stay_slower_than_pacman(level: int) -> None:
    """Pac-Man can always outrun a ghost in a straight line."""
    assert ghost_speed(level) < player_speed(level)
    assert chase_delay(level) > 0
