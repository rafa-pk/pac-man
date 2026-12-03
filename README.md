*This project has been created as part of the 42 curriculum by amaazouz, rvaz-da-.*

# Pacman

## Description
This project aims at recreating the classic Pacman arcade game in python, while adding some novelty and a GUI that feels a little more easygoing. We added a highscore system, cheat mode and different ghost behaviours, all while keeping the classical feel to the game.

A game is made of (at least) 10 levels. Every level is a new maze built by an external maze generator, with pacgums spread in the corridors, a super pacgum and a ghost in each corner, and Pac-Man starting in the middle. You have to eat everything before the time runs out without getting caught by the ghosts, and at the end your score can be saved in the leaderboard. The game is written with Pygame, and `make package` turns it into a standalone app that we upload to itch.io.

## Instructions

### Requirements
- [uv](https://docs.astral.sh/uv/), which installs Python 3.12 and every dependency by itself
- macOS or Linux (the Makefile relies on `uname`, `zip` and `find`)

### Install and run
`make install` must be run once before anything else: on top of creating the virtual environment, it unzips the maze generator wheel into the project folder.

```bash
make install
uv run python pac-man.py config.json
```

The program takes exactly one argument, a `.json` config file. With no argument, more than one, or a file that doesn't end in `.json`, it prints the usage and stops.

Or via make, with the following rules:
```bash
make install        # Installs virtual environment and required dependencies

make run            # Runs the program (and runs make install if not done already)

make debug          # Runs the program with python built-in debugging interface

make package        # Creates .zip package in the dist/ directory

make lint           # Runs flake8 and mypy for norm-checking

make lint-strict    # Runs flake8 and mypy --strict for strict typechecking

make clean          # Cleans cache files

make fclean         # Cleans cache files, virtual environment and everything else that was created at runtime
```

The unit tests are in `tests/` and run with:
```bash
uv run pytest
```

### Controls
| Key | Action |
| --- | --- |
| Arrows or WASD | Move Pac-Man (WASD is read by key position, so it is ZQSD on an AZERTY keyboard) |
| SPACE | Pause the game |
| C | Open the cheat menu (invincible, freeze ghosts, fast Pac-Man, extra life, skip level) |
| ESC | Back to the main menu during a game, quit from the main menu |
| UP / DOWN + ENTER, or the mouse | Use any menu |

## Configuration

The configuration file is standard JSON, plus comments: every line starting with `#` (spaces before it are fine) is ignored. The [config.json](config.json) at the root of the repo holds the default values and is a good starting point for your own file.

| Key | Type | Default | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `highscore_filename` | string | `"data/leaderboard.json"` | must end with `.json` | Where the leaderboard is saved |
| `levels` | list of `{"width": int, "height": int}` | the 10 levels below | 5 to 50 cells per side, at least 10 levels | Size of the maze of each level, in play order |
| `lives` | int | `3` | 1 to 9 | Lives at the start of a game |
| `pacgum` | int | `42` | 1 or more | Number of pacgums in each level (fewer if the maze has no room for them) |
| `points_per_pacgum` | int | `10` | 0 to 10000 | Points for a pacgum |
| `points_per_super_pacgum` | int | `50` | 0 to 10000 | Points for one of the 4 super pacgums in the corners |
| `points_per_ghost` | int | `200` | 0 to 10000 | Points for eating a blue ghost |
| `seed` | int | `42` | 1 or more | Seed of the first maze, so level 1 is always the same |
| `level_max_time` | int | `90` | 10 to 600 | Seconds per level before a life is lost |

The default levels are 15x15, 10x10, 5x5, 20x20, 25x25, 18x18, 42x42, 15x15, 20x20 and 42x42. The seed starts at 1 because the maze package reads 0 as "give me a random maze".

A small example (the keys that are not written get their default value):
```
{
    # A harder game: fewer lives, less time
    "lives": 3,
    "level_max_time": 45,
    "levels": [
        {"width": 30, "height": 30},
        {"width": 42, "height": 20}
    ]
}
```

A bad config never stops the game. Each key is checked on its own and every correction is printed on the error output, starting with `Config:`:
- an unknown key is ignored;
- a missing key, or a value of the wrong type (`"lives": "3"`, `"seed": true`...), gets its default value;
- a number outside its range is set to the nearest limit (`"lives": 50` becomes 9);
- a level with a size out of range is clamped the same way, a level that isn't a `{"width", "height"}` object is skipped, and if fewer than 10 levels are left, default levels are added to reach 10 (the example above gets levels 3 to 10 of the default list);
- a file that can't be read, isn't valid JSON or isn't a JSON object means the whole default configuration is used.

## Highscore system
The leaderboard is handled by the `Scores` class ([src/game/scores.py](src/game/scores.py)) and saved as a JSON file at the path given by `highscore_filename`:

```json
{
    "leaderboard": [
        {"name": "amaazouz", "score": 4250},
        {"name": "rafa", "score": 1830}
    ]
}
```

How it works:
- The file is loaded once, when the program starts. The scores are shown in the HIGHSCORES screen of the main menu, and the best one is also shown in the pause menu.
- When a game ends, won or lost, the end screen shows the final score and asks for a name. The name must be 1 to 10 letters, digits or spaces; if it isn't, the box is cleared and the rule is shown in red. Once the name is valid, the score is added, the list is sorted from best to worst, cut to the 10 best and written to disk right away, then the HIGHSCORES screen opens.
- If the file doesn't exist yet, the leaderboard simply starts empty. The file (and its folder) is created on the first save.
- If the file can't be read, isn't JSON or has no `"leaderboard"` list, a warning is printed and the game starts with an empty leaderboard; the next save replaces the broken file. Entries that break the rules (name too long, negative score, a boolean instead of a number...) are skipped one by one, so one bad line doesn't throw the others away.
- If saving fails (read-only folder, for example), a warning is printed and the game goes on.
- The packaged app doesn't write next to itself, since its folder can be read-only and is replaced by every new download: it saves the scores in the user's data folder instead (see [Downloadable app](#downloadable-app)).

Why we did it this way: a JSON file was the simplest thing that does the job. Ten entries don't need a database, Python reads and writes JSON with its standard library, and it's a plain text file that anyone can open and edit by hand, which is handy to check the error handling during the evaluation. Keeping the list in memory and rewriting the whole file at each save keeps the code short, and with 10 entries it costs nothing.

## Maze Generation
We were assigned the `mazegenerator` package (version 2.1.0), which is in the repo as a wheel: `mazegenerator-2.1.0-py3-none-any.whl`. We use it as it is, without touching its code: `make install` unzips the wheel into `mazegenerator/`, a folder that is ignored by git, flake8 and mypy since it isn't our code.

The whole package is one class. `MazeGenerator(size=(width, height), seed=seed)` builds the maze in its constructor, and its `maze` property gives a list of rows where each cell is a 4-bit mask of its closed walls (top = 1, right = 2, bottom = 4, left = 8). That's all the `Level` class ([src/game/level.py](src/game/level.py)) needs:

```python
from mazegenerator.mazegenerator import MazeGenerator

generator = MazeGenerator(size=(width, height), seed=seed)
maze = generator.maze  # maze[y][x] = closed walls of the cell (x, y)
```

A few things worth knowing:
- We leave `perfect` to its default, `False`. In that mode the package removes every dead end by opening extra walls, so the mazes have loops and Pac-Man always has a way to escape a ghost.
- Level 1 is generated with the `seed` of the config, so it's the same maze every game. All the other levels are generated with seed `0`, which the package treats as fully random.
- When the maze is at least 14 cells wide and 10 high, the package draws a "42" in the middle with fully closed cells (value 15). We kept them: nobody can enter them, and they double as the level timer. Smaller mazes don't get the "42" (the package prints a warning about it).
- The entry, exit and `shortest_path` of the package are not used, since Pac-Man has no exit.
- The call is wrapped in a `try/except`: if the generator fails, the error is printed with the size of the maze and the program stops cleanly with exit code 1, instead of showing a traceback.
- The package reseeds Python's global `random` module for each maze, so with seed 42 the global `random` would replay the same numbers in every game. That's why Inky and Clyde have their own `random.Random()` instead.

## Implementation

### Game loop and screens
The program is a state machine running at 60 frames per second. Each frame, the events are read and handed to the handler of the current screen: main menu, highscores, instructions, game or end screen. Every handler reads its events, updates what it needs and draws itself. The time elapsed since the last frame (`dt`) is passed down, so every movement and countdown is in seconds and does not depend on the frame rate.

### Levels
A game goes through every level of the config, in order. When a level starts, a maze is generated with its dimensions: the first one uses the seed from the config, every following one is random. The maze is a grid of cells where each cell stores its closed walls as a 4-bit mask (top = 1, right = 2, bottom = 4, left = 8). Cells with all four walls closed (15) draw the "42" pattern in the middle of the maze: nothing can enter them.

On each level:
- Pac-Man starts on the free cell closest to the centre of the maze.
- The pacgums are spread evenly over the free cells, leaving out the corners, the "42" cells and Pac-Man's starting cell.
- The four super pacgums sit in the four corners, which are also the starting cells of the four ghosts.
- The "42" cells double as the timer: they turn off one by one, from the top, as the level time runs out.

The level is cleared once every pacgum and super pacgum has been eaten, and the game is won once the last level is cleared.

### Movement
Pac-Man and the ghosts share the same movement logic. A character is always either on a cell or between two cells, and glides from one cell centre to the next at a speed in cells per second. Directions are only chosen at a cell centre, so nobody can ever cut through a wall.

Pac-Man remembers the last arrow (or WASD) key pressed and takes that direction as soon as the corridor allows it; until then it keeps going straight, and it stops against a wall. Turning back is the only move that happens immediately, even between two cells. WASD is read by physical key position, so the same keys work as ZQSD on an AZERTY keyboard.

The speeds depend on the level, see [Difficulty](#difficulty).

### Ghosts
Every ghost picks a target cell, then at each cell centre takes the open way whose next cell is closest to that target. Distances are counted along the corridors with a breadth-first search from the target. A ghost never turns back on its own, except in a dead end. What makes the four ghosts different is how they choose their target:
- **Blinky** (red) aims straight at Pac-Man's cell.
- **Pinky** (pink) aims 4 cells ahead of Pac-Man to cut it off, ignoring walls as in the arcade game.
- **Inky** (cyan) chases like Blinky, but takes a random way at half of the crossings.
- **Clyde** (orange) ignores Pac-Man and heads for a new random cell at every crossing.

The ghosts don't all chase at once: at the start of a level and after each lost life, they first patrol around their own corner (the "scatter" mode of the arcade game), then start the chase one by one, Blinky first, then Pinky, Inky and Clyde. While patrolling, a ghost aims at its corner; since it never turns back, it circles around it instead of stopping there. It is still dangerous if Pac-Man runs into it.

When Pac-Man eats a super pacgum, every ghost turns blue for 6 seconds: it moves at half speed and takes the way farthest from Pac-Man instead. It flashes white during its last 2 seconds. An eaten ghost gives points and leaves only its eyes, which go back to its corner at twice its speed; the ghost comes back to life there, at least 5 seconds after being eaten.

### Difficulty
Every level is a bit harder than the one before, whatever the mazes of the config are. Everything is set in [src/difficulty.py](src/difficulty.py), from the level number:
- Pac-Man moves at 3 cells per second on level 1, and 0.15 faster on each following level.
- The ghosts move at 75 % of Pac-Man's speed on level 1, and 2 % more on each following level: they get faster, and closer to Pac-Man's speed.
- The ghosts start the chase 3 seconds apart on level 1 (Blinky after 3 s, Clyde after 12 s), and 0.25 s sooner on each following level.

| Level | Pac-Man | Ghosts | A new ghost chases every |
| --- | --- | --- | --- |
| 1 | 3.00 cells/s | 2.25 cells/s (75 %) | 3 s |
| 5 | 3.60 cells/s | 2.99 cells/s (83 %) | 2 s |
| 10 and after | 4.35 cells/s | 4.05 cells/s (93 %) | 0.75 s |

From level 10 on, the difficulty stops rising, so a config with more levels stays playable. The ghosts are always slower than Pac-Man: in the arcade game the gap is smaller, but there the ghosts aim in a straight line and regularly go back to their corners, while ours always chase along the shortest path.

### Lives and time
Touching a ghost that is not blue costs a life, and so does running out of time on a level. After a lost life, Pac-Man and the ghosts go back to their starting cells, the ghosts patrol their corners again before chasing, and the level timer starts again; the pacgums already eaten stay eaten. When no life is left, the game is over.

### Menus during a game
- **SPACE** pauses the game, showing the current score and the best saved score.
- **C** opens the cheat menu, made for the evaluation: become invincible, freeze the ghosts, make Pac-Man 50 % faster (these three are switched on and off, and stay on in the next levels), take an extra life (up to 9), or skip the level.
- **ESC** goes back to the main menu.

While a menu is open the game is frozen, and every menu can be used with the keyboard or the mouse.

### End of the game
After a victory or a game over, the player can type a name (1 to 10 letters, digits or spaces) to save the score. The leaderboard keeps the 10 best scores, best first.

### Display
The window opens at 90 % of the screen and can be resized or put in fullscreen. The HUD takes the left part of the window and the maze the rest. The cell size (at most 50 pixels) is computed so that the biggest maze of the config fits, and every maze is drawn from the same left edge, so the maze does not jump around between levels. Pac-Man, the ghosts and the pacgums are drawn in code; the font and the logo are the only files loaded.

### Configuration errors
The config file never stops the program. Each key is checked on its own: an unknown key is ignored, a missing or invalid value is replaced by its default, and a number outside its range is set to the nearest limit. If fewer than 10 valid levels are given, default levels are added to reach 10. Every correction is printed on the error output. A file that cannot be read or is not valid JSON means the whole default configuration is used.

### Downloadable app
`make package` builds a standalone app with PyInstaller, holding the assets and the default config, and zips it with [INSTRUCTIONS.txt](INSTRUCTIONS.txt) (controls, rules, cheats and configuration). Started with a double click, it uses the config it carries; started from a terminal with the path of a `.json` file, it uses that one instead. It saves the scores in the user's data folder (`~/Library/Application Support/Pacman42` on macOS, `~/.local/share/Pacman42` on Linux).

### Crash guard
On top of the checks above, `main()` catches any error left: the program closes its window, prints one `Error:` line and exits with code 1, never with a traceback. If the maze package is missing, the message says to run `make install`.

## General Software Architecture

```
pac-man.py            entry point and screen state machine
config.json           default configuration
INSTRUCTIONS.txt      instructions shipped in the downloadable zip
project_management/   planning, budget, risks and progress tracking
src/
├── parser.py         config loading and validation (pydantic)
├── constants.py      sizes, colors and file paths
├── difficulty.py     speeds and start of the chase, level by level
├── gui.py            all the drawing, and hit-testing of buttons
├── mover.py          movement on the grid, shared by Pac-Man and the ghosts
├── player.py         Pac-Man
├── ghost.py          the four ghosts and their behaviours
├── pathfinding.py    breadth-first search along the corridors
└── game/
    ├── gameplay.py   one game: levels, score, lives, timer, menus
    ├── level.py      one maze with its pacgums and characters
    └── scores.py     leaderboard saved as JSON
tests/                pytest suite
```

The program is split into layers, each one only talking to the one below it:

1. **`Pacman`** (`pac-man.py`) owns the window and the main loop, and switches between screens. It creates a `Gameplay` when a game starts and reads the result when it ends.
2. **`Gameplay`** runs one game from the first level to the end: it loads each `Level`, sends the keys to Pac-Man, moves the characters, applies the rules (eating, collisions, lives, timer) and opens the pause and cheat menus.
3. **`Level`** builds one maze with the external maze package and places the pacgums, Pac-Man and the ghosts on it.
4. **`Player`** and **`Ghost`** both inherit from the abstract class **`Mover`**, which handles the movement from cell to cell. Each subclass only decides which way to go at a cell centre. `Pinky`, `Inky` and `Clyde` inherit from `Ghost` and only change how the target is chosen.

Two modules sit beside these layers:
- **`GUI`** does all the drawing. The game logic never draws, it calls GUI methods with what to show; GUI never changes the game.
- **`Parser`** turns the config file into a validated `Config` object, which is read everywhere else; **`Scores`** loads and saves the leaderboard.

## Project Management
We were two on this project and kept the organisation simple: a written plan at the start, one feature at a time, and git to keep track of everything. The tracking itself is one workbook (in French), [project_management/Pacman-42-Suivi-projet.xlsx](project_management/Pacman-42-Suivi-projet.xlsx), with one tab per document:
- **PID**: goal, scope, deliverables, milestones, roles, budget and key risks, as decided at the kick-off;
- **Project planning**: the breakdown of the work in 13 macro-tasks, each task with its dates, estimate, phase, status and owner, and a Gantt chart;
- **Budget** and **Plan de charge**: the hours per phase, per macro-task and per person, computed from the planning;
- **Risks**: the risks we saw, their impact and how we planned to limit them;
- **Actions**: the short-term actions decided together;
- **Journal replanif**: every update of the planning, with the status and dates of each task before and after, and what we found at that point.

How we worked:
- **Plan first.** Before writing the gameplay, we wrote a short plan of the game engine (the `Gameplay` and `Level` classes, what each one is responsible for, and the rules of the game). It became the base of the architecture described above.
- **One feature, one owner.** Each feature was taken from start to end by one of us (code, tests, display), so we rarely worked on the same file at the same time.
- **Always playable.** Features were added in small steps that each left the game working: movement, then eating and levels, then one ghost, then the next one, and so on.
- **Tests along the way.** Most features came with their pytest tests in the same commit. The suite ended up at about 175 tests, which made the late refactors much less scary.

Who did what:
- **amaazouz**: config parsing and validation, movement on the grid shared by Pac-Man and the ghosts, breadth-first search, Blinky, Pinky and Inky, edible ghosts, level timer, highscore fixes, the arcade look of the GUI and mouse support, most of the tests.
- **rvaz-da-**: project skeleton (Makefile, window, main menu and state machine, first version of the scores and the GUI), pause menu and end screen, Clyde, placement of the mazes in the window, resizable window, packaging with PyInstaller, linting and README.

Timeline:
| Dates | What was done |
| --- | --- |
| 10 Oct | Skeleton: Makefile, window, main menu, maze package plugged in |
| 18 Oct | Plan of the game engine |
| 21 Oct | Config validation, Pac-Man movement, pacgums and levels, Blinky with the BFS |
| 25 to 27 Oct | New GUI, Pinky, edible ghosts, highscore fixes, level timer, Inky |
| 31 Oct to 2 Nov | Resizable window, pause menu, end screen, Clyde |
| 3 to 8 Nov | Packaging, lint, README |

Problems we ran into:
- **Ghosts doing the same moves every game.** The maze package reseeds the global `random` with the seed of level 1, so Inky and Clyde, which used `random`, replayed exactly the same moves. Giving them their own `random.Random()` fixed it.
- **The packaged app.** Once built with PyInstaller, the game couldn't find its assets and couldn't write the scores next to itself, and macOS adds a `-psn_...` argument when an app is opened with a double click. We had to change how file paths and arguments are handled (`resource_path`, `user_data_path` in [src/constants.py](src/constants.py)).
- **Highscores.** The first version broke when the game was launched a second time with an existing file, and didn't check the name rule properly. The `Scores` class was rewritten with its own tests.

## Resources

### Pygame
- Clear Code, *The ultimate introduction to Pygame* (YouTube): https://www.youtube.com/watch?v=AY9MnQ4x3zk&t=5723s. This is the video we learned Pygame with: the game loop, surfaces and rects, events, text, and the clock to control the frame rate.
- Pygame documentation: https://www.pygame.org/docs/, mostly the `pygame.draw`, `pygame.font`, `pygame.event` and `pygame.display` pages (fullscreen and resizable window).

### Ghosts and Pac-Man rules
- Chad Birch, *Understanding Pac-Man Ghost Behavior* (GameInternals): https://gameinternals.com/understanding-pac-man-ghost-behavior
- Jamey Pittman, *The Pac-Man Dossier*: https://www.gamedeveloper.com/design/the-pac-man-dossier

From these two articles we took the idea of a target cell per ghost, the choice of the next cell at each crossing, the rule that ghosts never turn back on their own, the tie order (up, left, down, right), Pinky aiming 4 cells ahead of Pac-Man and the frightened mode. What we changed: the arcade measures the distance to the target in a straight line, we measure it along the corridors with a BFS, and Inky and Clyde are our own simpler versions (in the arcade, Inky's target depends on Blinky's position and Clyde switches between chasing and going back to its corner).

### Pathfinding (BFS)
- Breadth-first search, Wikipedia: https://en.wikipedia.org/wiki/Breadth-first_search
- Amit Patel, *Introduction to the A\* Algorithm* (Red Blob Games), the breadth-first search part: https://www.redblobgames.com/pathfinding/a-star/introduction.html
- Amit Patel, *Flow Field Pathfinding for Tower Defense* (Red Blob Games): https://www.redblobgames.com/pathfinding/tower-defense/. This is the trick our ghosts use: one BFS from the target gives the distance of every cell, then the ghost just steps to the neighbour with the smallest distance.
- Python documentation, `collections.deque` (the BFS queue): https://docs.python.org/3/library/collections.html#collections.deque

### Tools and libraries
- pydantic documentation (config validation, strict fields, `ValidationError`): https://docs.pydantic.dev/latest/
- PyInstaller documentation, especially the run-time information page (`sys.frozen`, `sys._MEIPASS`): https://pyinstaller.org/en/stable/runtime-information.html
- uv documentation: https://docs.astral.sh/uv/
- itch.io, getting started as a creator (uploading the build): https://itch.io/docs/creators/getting-started
- mypy documentation: https://mypy.readthedocs.io/
- Font: *Press Start 2P* by CodeMan38, under the SIL Open Font License (see `assets/Press_Start_2P/OFL.txt`): https://fonts.google.com/specimen/Press+Start+2P

### How we used AI
We used AI (Claude) the way the subject asks: to save time on repetitive work and to push our own thinking, not to write the game in our place.
- **To challenge us.** We explained our choices to it (the state machine, the BFS of the ghosts, the config validation...) and asked it to find the weak spots and the questions an evaluator could ask. It often pointed at cases we hadn't thought about, and it was a good way to check that we really understood our own code.
- **For the tests.** It helped us list edge cases (broken config files, invalid names, tiny or huge mazes...) and write part of the pytest tests. We read and ran every one of them, and only kept the ones we could explain.
- **For explanations.** When we discovered a library or a notion (pydantic validation errors, how PyInstaller bundles data files, how the original ghosts behave), we asked for explanations, then checked them against the documentation listed above.
- **For the writing and the tracking.** It helped with the wording of the docstrings and of this README, and with keeping the planning of the project management workbook up to date.

Nothing was kept without being read, tested and understood by us, and we can explain any part of the project.
