# A-Maze-ing

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/amazing.md)

`torture amazing ~/A-Maze-Ing` (or `torture ~/A-Maze-Ing`: a folder with `a_maze_ing.py`
is detected). Subject v2.3.

## How the program is run

`python3 a_maze_ing.py <config>` from your folder, with configs ftorture writes in a
temporary folder (`OUTPUT_FILE` there too). stdin is closed and `$DISPLAY` is unset, so
the interactive display stops (or times out) once the maze is written: only the output
file is judged, like the subject's Moulinette. If a module is missing with `python3`
(`mlx`…), the project's `.venv` / `venv` Python is tried; if none has it, the test says to
run `make install`.

## What is judged in the output file

The rules of the subject (and of its `maze_analyzer.py`):

- **Format**: one hexadecimal digit per cell, row by row, an empty line, the entry `x,y`,
  the exit `x,y`, the shortest path in `N`/`E`/`S`/`W`; every line ends with `\n`.
- **Validity**: the grid has the configured size, entry and exit are the configured ones,
  every shared wall is encoded the same way on both sides, the outer border is closed.
- **Connectivity**: every cell is reachable from the entry, except the fully closed cells
  of the "42" pattern. Without such cells, the program must print a message (mentioning
  "42") saying the maze is too small; a 20x15 maze or larger needs at least 8 closed cells.
- **Corridors**: no 3x3 open area.
- **Path**: it follows open passages from the entry to the exit and is a shortest one.
- **PERFECT=True**: no loop at all.
- **PERFECT=False** (Pac-Man board): the 4 corners and the centre (any of the middle
  cells for an even size) are open corridors, at least 2 independent loops, at most 2 real
  dead-ends (a dead-end walled only by the "42" or the border is tolerated).

Sizes tested: 20x15, 30x20 with inner entry and exit, 40x8 (3 runs), 6x5 (too small for
the "42"), 80x60; Pac-Man 20x15, 31x21 (3 runs), 40x8, 24x18.

## Errors

No argument, a missing config file, bad syntax, a missing mandatory key, an entry outside
the maze, entry = exit, a size of 0 or negative, `PERFECT=maybe`: a clear message, never a
traceback, never a hang.

## Other tests (▲ where the subject leaves a choice)

- ▲ `SEED=42` twice gives the same maze (the seed key name is yours: check it yourself if
  it is not `SEED`).
- ▲ The interactive display stops at the end of input without a traceback.
- The `mazegen-*.whl` / `.tar.gz` at the root installs with `pip --no-deps --target` in a
  temporary folder and exposes a class.

## Checks

Required files (`a_maze_ing.py`, `Makefile`, `README.md`, `LICENSE.md`, `.gitignore`), a
default config with the 6 mandatory keys, the Makefile rules `install run debug clean lint`
(`make -n lint` must show `flake8` and `mypy` with the subject's 5 flags), the package and
what rebuilds it (`pyproject.toml` / `setup.py`), the license text, the README (42
attribution, sections, algorithm, config format, reusable module, team, AI usage), flake8,
mypy with the lint flags (✘), `mypy --strict` (▲, optional in the subject), docstrings on
every function and class, `open()` outside a `with` (▲).
