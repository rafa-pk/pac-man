# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

A pygame Pac-Man-style game for the 42 curriculum. Dependencies are managed with `uv`; Python 3.12+.

## Commands

```sh
make install       # uv sync, then unpack the maze wheel into ./mazegenerator/ (required once)
make run           # install, then run: uv run python pac-man.py config.json
make debug         # run under pdb
make lint          # flake8 + mypy
make lint-strict   # flake8 + mypy --strict
make package       # PyInstaller app, zipped into dist/
make clean         # caches only; `make fclean` also removes .venv, mazegenerator/, build/, dist/

uv run pytest                                        # all tests
uv run pytest tests/test_ghost.py                    # one file
uv run pytest tests/test_ghost.py::test_name         # one test
uv run pytest -k pinky                               # by keyword
```

`mazegenerator` is not a uv dependency: it is the vendored `mazegenerator-2.1.0-py3-none-any.whl`, unzipped into the gitignored `./mazegenerator/` by `make install`. Without that step, anything importing `src/game/level.py` fails, tests included.

`tests/conftest.py` sets `SDL_VIDEODRIVER=dummy`, so tests never open a window.

## Architecture

**Screen state machine (`pac-man.py`).** `Pacman` owns the window and the 60 FPS loop, and dispatches each frame to one handler per state (`main_menu`, `highscores`, `instructions`, `game`, `game_end`). The filename's hyphen means it can't be imported by name, so `Gameplay` types it as `Any` and tests load it through `importlib.import_module("pac-man")`. `Gameplay` talks back by setting attributes on it directly (`state`, `game_active`, `finished`, `win`, `final_score`, `running`).

**Game session (`src/game/`).** `Gameplay` lives for one game: score, lives, timer, level progression, pause and cheat menus, and the per-frame order: the player moves, then each ghost moves and is checked for a collision in the same loop, then the level-cleared and time checks run. Losing a life returns at once, so the remaining ghosts skip that frame. `Level` holds one maze plus its pacgums, player and ghosts, and is rebuilt on each level. Only the first level uses `config.seed`; later levels use `RANDOM_SEED` (0), which makes the maze package pick a random maze. `Gameplay.relayout()` re-fits the maze on window resize without touching game state.

**Movement (`src/mover.py`).** `Mover` is the abstract base of `Player` and `Ghost`. Positions are a `cell` plus a `progress` from 0 to 1 towards the next cell, and `choose_direction()` is only called at cell centres (`progress == 0`). `update()` returns the cells reached, which is how `Gameplay` detects eating.

**Ghosts (`src/ghost.py`).** Each ghost sets `target`; the base `choose_direction()` runs a BFS from it (`src/pathfinding.py`) and takes the best open way, never reversing except in a dead end. Blinky is the base `Ghost`; `Pinky`, `Inky` and `Clyde` override `chase()` and/or `choose_direction()`. Edible ghosts maximise distance instead, and eaten ghosts head back to their corner. `Inky` and `Clyde` need their own `random.Random()`, because the maze package reseeds the global `random` module.

**Maze encoding.** `maze[y][x]` is a bitmask of closed walls (`TOP, RIGHT, BOTTOM, LEFT = 1, 2, 4, 8` in `src/constants.py`). A value of `15` is a fully closed cell, used for the "42" logo pattern: it is unreachable, and it also serves as the level's time gauge (`Gameplay._lit_logo`).

**Rendering (`src/gui.py`).** All drawing is here, with positions computed from the window size. Per the module docstring, only MLX-like primitives are used: pixels (`set_at`), images (`blit`) and text. Pac-Man, ghost and pacgum sprites are generated in code; the only image loaded at runtime is `assets/pacman_logo.png`. Pause and cheat panels are defined as data in `PANELS`, and `Gameplay` dispatches on the button labels, so a label change must be made in both.

**Config (`src/parser.py`).** `Parser.get_config` never raises: each key is validated on its own by pydantic, out-of-range integers are clamped to the limit, other invalid values fall back to the default, and every correction is reported on stderr. `config.json` allows `#` comment lines, which are stripped before JSON parsing. There are always at least 10 levels (`MIN_LEVELS`), padded from `DEFAULT_LEVELS`.

**Leaderboard (`src/game/scores.py`).** Top 10 stored as JSON. Broken files or entries are reported and skipped, and the game still starts. Names must be 1 to 10 letters, digits or spaces.

**Packaged app.** Shipped files must be resolved with `resource_path()`, never a path relative to the working directory. When `frozen()`, scores go to the user data folder via `user_data_path()`, and `main()` falls back to the bundled `config.json`. `make package` bundles all of `assets/` plus `config.json`, so a shipped file anywhere else needs its own `--add-data` flag.

## Conventions

- `src/parser.py` says the rules must stay in sync with a "Configuration" section of the README, and `config.json` refers to it too, but `README.md` is not in the repository yet.
- `plan.md` is an early design note and is out of date (for example, running out of time now costs a life rather than ending the game, and the per-frame logic it assigns to `Level` lives in `Gameplay`).
