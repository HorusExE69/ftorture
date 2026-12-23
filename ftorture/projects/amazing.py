"""A-Maze-ing (v2.3): a maze generator with a hexadecimal output file.

The program runs as `python3 a_maze_ing.py <config>` (the project's .venv
Python when there is one), stdin closed and no $DISPLAY, so the interactive
display stops or times out once the maze is written; only the output file is
judged, like the subject's Moulinette and maze_analyzer.py:

- format: one hex digit per cell, a blank line, the entry, the exit, the
  shortest path (N/E/S/W), every line ending with \\n;
- coherent shared walls, closed outer border, entry/exit from the config;
- every cell reachable but the fully closed "42" cells (a message must say so
  when the maze is too small for it), no 3x3 open area, the path valid and
  shortest;
- PERFECT=True: no loop; PERFECT=False (Pac-Man board): corners and centre
  open, at least 2 independent loops, at most 2 real dead-ends.

Configuration errors must give a clear message, never a traceback. The checks
cover the Makefile rules, the README, LICENSE.md, the mazegen-* package
(installed with pip in a temporary folder), flake8, mypy with the lint flags,
and docstrings.
"""
import ast
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from .python import PyOutcome, PySuite, PyTestCase, PythonProject, run_python_subprocess
from ..checks import CheckSession
from ..runtime import Context
from ..subject.common import check_readme, project_files
from ..subject.python import ExerciseSpec, check_flake8, check_uncalled

SKIP_DIRS = {".venv", "venv", "env", ".env", ".tox", "build", "dist", "__pycache__", ".mypy_cache", ".git",
             "site-packages", "node_modules", ".pytest_cache"}
LINT_FLAGS = ("--warn-return-any", "--warn-unused-ignores", "--ignore-missing-imports", "--disallow-untyped-defs",
              "--check-untyped-defs")
N, E, S, W = 1, 2, 4, 8
STEPS = {N: (-1, 0, S), E: (0, 1, W), S: (1, 0, N), W: (0, -1, E)}
LETTERS = {"N": N, "E": E, "S": S, "W": W}


# ---- running the program -----------------------------------------------------
MISSING_MODULE = re.compile(r"No module named '?([\w.]+)'?")
_PYTHON: dict[Path, str] = {}


def pythons(directory: Path) -> list[str]:
    """python3 (the subject's command), then the project's virtualenvs."""
    found = [shutil.which("python3") or sys.executable]
    found += [str(path) for name in (".venv", "venv", "env") if (path := directory / name / "bin" / "python3").exists()]
    return list(dict.fromkeys(found))


def run_program(ctx: Context, directory: Path, args: list[str], timeout: int) -> tuple[int, str, str]:
    """python3 a_maze_ing.py ARGS, stdin closed, no $DISPLAY. When a module is
    missing (mlx...), the next interpreter that has it is used from then on."""
    env_backup = {key: ctx.env.pop(key) for key in ("DISPLAY", "WAYLAND_DISPLAY") if key in ctx.env}
    try:
        candidates = [_PYTHON[directory]] if directory in _PYTHON else pythons(directory)
        for python in candidates:
            result = run_python_subprocess(ctx, [python, "a_maze_ing.py", *args], cwd=directory, stdin="",
                                           timeout=timeout)
            if not MISSING_MODULE.search(result[1] + result[2]):
                _PYTHON[directory] = python
                return result
        return result
    finally:
        ctx.env.update(env_backup)


def missing_module(stdout: str, stderr: str) -> PyOutcome | None:
    match = MISSING_MODULE.search(stdout + stderr)
    if match:
        return PyOutcome(False, f"module {match.group(1)!r} missing: install the dependencies (make install) "
                         "in python3 or in the project's .venv")
    return None


def config_text(width: int, height: int, entry: tuple[int, int], exit_: tuple[int, int], perfect: bool,
                output: Path, extra: str = "") -> str:
    return (f"# ftorture\nWIDTH={width}\nHEIGHT={height}\nENTRY={entry[0]},{entry[1]}\n"
            f"EXIT={exit_[0]},{exit_[1]}\nOUTPUT_FILE={output}\nPERFECT={perfect}\n{extra}")


# ---- the output file ---------------------------------------------------------
@dataclass
class Maze:
    grid: list[list[int]]
    entry: tuple[int, int] | None        # (row, col)
    exit: tuple[int, int] | None
    path: str

    @property
    def rows(self) -> int:
        return len(self.grid)

    @property
    def cols(self) -> int:
        return len(self.grid[0]) if self.grid else 0

    def inside(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def closed(self, row: int, col: int) -> bool:
        return self.grid[row][col] == 15

    def opened(self, row: int, col: int, side: int) -> bool:
        d_row, d_col, back = STEPS[side]
        other = (row + d_row, col + d_col)
        return self.inside(*other) and not self.grid[row][col] & side and not self.grid[other[0]][other[1]] & back

    def passages(self, row: int, col: int) -> list[tuple[int, int]]:
        return [(row + STEPS[s][0], col + STEPS[s][1]) for s in STEPS if self.opened(row, col, s)]

    def region(self, start: tuple[int, int]) -> dict[tuple[int, int], int]:
        """Distance from start to every reachable cell."""
        seen = {start: 0}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            for nxt in self.passages(*cell):
                if nxt not in seen:
                    seen[nxt] = seen[cell] + 1
                    queue.append(nxt)
        return seen


def parse(raw: str) -> tuple[Maze | None, list[str]]:
    problems = []
    if not raw.endswith("\n"):
        problems.append("the file does not end with \\n (every line must)")
    lines = raw.split("\n")
    if "" not in lines[:-1]:
        return None, problems + ["no empty line between the grid and the entry / exit / path"]
    blank = lines.index("")
    grid_lines, footer = lines[:blank], [line for line in lines[blank + 1:] if line != ""]
    grid: list[list[int]] = []
    for number, line in enumerate(grid_lines, 1):
        if not re.fullmatch(r"[0-9A-Fa-f]+", line):
            return None, problems + [f"line {number}: {line[:40]!r} is not a row of hexadecimal digits"]
        grid.append([int(char, 16) for char in line])
    if not grid or any(len(row) != len(grid[0]) for row in grid):
        return None, problems + ["the grid is empty or not rectangular"]

    def coordinate(text: str) -> tuple[int, int] | None:
        match = re.fullmatch(r"\s*(\d+)\s*,\s*(\d+)\s*", text)
        return (int(match.group(2)), int(match.group(1))) if match else None
    if len(footer) < 3:
        return None, problems + [f"after the empty line: {len(footer)} line(s), expected entry, exit and path"]
    entry, exit_ = coordinate(footer[0]), coordinate(footer[1])
    if entry is None or exit_ is None:
        problems.append(f"entry / exit lines {footer[0]!r} / {footer[1]!r} are not 'x,y'")
    if not re.fullmatch(r"[NESW]*", footer[2]):
        problems.append(f"the path line {footer[2][:40]!r} must use only N, E, S, W")
    return Maze(grid, entry, exit_, footer[2]), problems


def judge(maze: Maze, width: int, height: int, entry: tuple[int, int], exit_: tuple[int, int],
          perfect: bool, says_42: bool) -> tuple[list[str], str]:
    """Problems (the subject's rules), and a short summary."""
    problems: list[str] = []
    if (maze.cols, maze.rows) != (width, height):
        return [f"the grid is {maze.cols}x{maze.rows}, the config asks {width}x{height}"], ""
    want_entry, want_exit = (entry[1], entry[0]), (exit_[1], exit_[0])
    if maze.entry != want_entry or maze.exit != want_exit:
        problems.append(f"entry / exit lines give {maze.entry} / {maze.exit} (row, col), "
                        f"the config asks {want_entry} / {want_exit}")
    incoherent = sorted({(r, c) for r in range(height) for c in range(width) for side, (dr, dc, back)
                         in STEPS.items() if maze.inside(r + dr, c + dc)
                         and bool(maze.grid[r][c] & side) != bool(maze.grid[r + dr][c + dc] & back)})
    if incoherent:
        r, c = incoherent[0]
        problems.append(f"{len(incoherent)} cell(s) encode a shared wall differently from their neighbour "
                        f"(first at x={c}, y={r})")
    border = [(r, c) for r in range(height) for c in range(width) for side, (dr, dc, _) in STEPS.items()
              if not maze.inside(r + dr, c + dc) and not maze.grid[r][c] & side]
    if border:
        problems.append(f"{len(border)} open wall(s) on the outer border (first at x={border[0][1]}, y={border[0][0]})")
    closed = {(r, c) for r in range(height) for c in range(width) if maze.closed(r, c)}
    if want_entry in closed or want_exit in closed:
        problems.append("the entry or the exit is a fully closed cell")
    region = maze.region(want_entry)
    lost = [(r, c) for r in range(height) for c in range(width) if (r, c) not in region and (r, c) not in closed]
    if lost:
        problems.append(f"{len(lost)} cell(s) cannot be reached from the entry (only the '42' cells may be "
                        f"isolated; first at x={lost[0][1]}, y={lost[0][0]})")
    if want_exit not in region:
        problems.append("the exit cannot be reached from the entry")
    elif maze.path is not None:
        row, col = want_entry
        for step, letter in enumerate(maze.path):
            side = LETTERS.get(letter, 0)
            if not side or not maze.opened(row, col, side):
                problems.append(f"the path goes through a wall at step {step + 1} ({letter} from x={col}, y={row})")
                break
            row, col = row + STEPS[side][0], col + STEPS[side][1]
        else:
            if (row, col) != want_exit:
                problems.append(f"the path ends at x={col}, y={row}, not at the exit")
            elif len(maze.path) != region[want_exit]:
                problems.append(f"the path has {len(maze.path)} steps, the shortest one {region[want_exit]}")
    for r in range(height - 2):
        for c in range(width - 2):
            if all(maze.opened(r + i, c + j, E) for i in range(3) for j in range(2)) and \
                    all(maze.opened(r + i, c + j, S) for i in range(2) for j in range(3)):
                problems.append(f"a 3x3 open area at x={c}..{c + 2}, y={r}..{r + 2} (corridors are 2 wide at most)")
                break
        else:
            continue
        break
    if not closed and not says_42:
        problems.append("no '42' pattern (fully closed cells) and no message saying the maze is too small for it")
    if closed and width >= 20 and height >= 15 and len(closed) < 8:
        problems.append(f"only {len(closed)} fully closed cell(s): the '42' pattern needs more")
    edges = sum(1 for cell in region for nxt in maze.passages(*cell) if nxt in region and nxt > cell)
    loops = edges - len(region) + 1
    dead = 0
    for cell in region:
        if len(maze.passages(*cell)) != 1:
            continue
        r, c = cell
        if any(maze.grid[r][c] & side and maze.inside(r + dr, c + dc) and not maze.closed(r + dr, c + dc)
               for side, (dr, dc, _) in STEPS.items()):
            dead += 1
    if perfect:
        if loops:
            problems.append(f"PERFECT=True but {loops} loop(s): there must be exactly one path between any two cells")
    else:
        rows_mid = {height // 2} if height % 2 else {height // 2 - 1, height // 2}
        cols_mid = {width // 2} if width % 2 else {width // 2 - 1, width // 2}
        corners = [(0, 0), (0, width - 1), (height - 1, 0), (height - 1, width - 1)]
        if any(cell not in region for cell in corners) or not any((r, c) in region for r in rows_mid
                                                                  for c in cols_mid):
            problems.append("PERFECT=False: the 4 corners and the centre must be open corridors")
        if loops < 2:
            problems.append(f"PERFECT=False: {loops} independent loop(s), at least 2 needed")
        if dead > 2:
            problems.append(f"PERFECT=False: {dead} real dead-ends, at most 2 tolerated")
    summary = f"{loops} loop(s), {dead} dead-end(s), {len(closed)} closed cell(s)"
    return problems, summary


def _maze_case(width: int, height: int, entry: tuple[int, int], exit_: tuple[int, int], perfect: bool,
               runs: int = 1, timeout: int = 20):
    def runner(ctx: Context, directory: Path, base_timeout: int) -> PyOutcome:
        shown = f"{width}x{height} ENTRY={entry[0]},{entry[1]} EXIT={exit_[0]},{exit_[1]} PERFECT={perfect}"
        for attempt in range(runs):
            with tempfile.TemporaryDirectory(prefix="ftorture-maze-") as tmp:
                output = Path(tmp) / "maze_output.txt"
                config = Path(tmp) / "config.txt"
                config.write_text(config_text(width, height, entry, exit_, perfect, output), encoding="utf-8")
                status, stdout, stderr = run_program(ctx, directory, [str(config)], max(timeout, base_timeout))
                if (missing := missing_module(stdout, stderr)) is not None:
                    return missing
                if "Traceback (most recent call last)" in stderr and not output.is_file():
                    return PyOutcome(False, "the program crashed: " + stderr.strip().splitlines()[-1],
                                     input_desc=shown, actual=stderr.strip()[-400:])
                if not output.is_file():
                    return PyOutcome(False, "no OUTPUT_FILE written" + (" (timeout)" if status == 124 else ""),
                                     input_desc=shown, actual=(stdout + stderr).strip()[-300:],
                                     timed_out=status == 124)
                raw = output.read_text(encoding="utf-8", errors="replace")
            maze, problems = parse(raw)
            summary = ""
            if maze is not None:
                more, summary = judge(maze, width, height, entry, exit_, perfect, "42" in stdout + stderr)
                problems += more
            if problems:
                run = f" (run {attempt + 1})" if runs > 1 else ""
                return PyOutcome(False, "; ".join(problems[:3]), input_desc=shown + run, actual=raw[:400])
        return PyOutcome(True, summary)
    return runner


def _error_case(lines: str | None, needle: str = ""):
    """A wrong call or config: a message, no traceback, no hang."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        with tempfile.TemporaryDirectory(prefix="ftorture-maze-") as tmp:
            args: list[str] = []
            if lines is not None:
                config = Path(tmp) / "config.txt"
                if lines != "MISSING":
                    config.write_text(lines.replace("{out}", str(Path(tmp) / "out.txt")), encoding="utf-8")
                args = [str(config)]
            status, stdout, stderr = run_program(ctx, directory, args, max(timeout, 10))
        shown = "python3 a_maze_ing.py" + (" <config>" if args else "")
        desc = shown + ("" if lines in (None, "MISSING") else ": " + " | ".join(
            line for line in lines.splitlines() if line and not line.startswith(("OUTPUT", "#"))))
        if (missing := missing_module(stdout, stderr)) is not None:
            return missing
        if "Traceback (most recent call last)" in stderr:
            return PyOutcome(False, "the program crashed: " + stderr.strip().splitlines()[-1], input_desc=desc,
                             actual=stderr.strip()[-400:])
        if status == 124:
            return PyOutcome(False, "still running: the error was not reported", input_desc=desc, timed_out=True)
        if not (stdout + stderr).strip():
            return PyOutcome(False, "no error message", input_desc=desc)
        return PyOutcome(True)
    return runner


def _base(**changes: str) -> str:
    keys = {"WIDTH": "20", "HEIGHT": "15", "ENTRY": "0,0", "EXIT": "19,14", "OUTPUT_FILE": "{out}",
            "PERFECT": "True"}
    keys.update(changes)
    return "".join(f"{key}={value}\n" for key, value in keys.items() if value != "-")


def _reproducible(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """The same SEED twice gives the same maze ("reproducibility via a seed")."""
    outputs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory(prefix="ftorture-maze-") as tmp:
            output = Path(tmp) / "out.txt"
            config = Path(tmp) / "config.txt"
            config.write_text(config_text(20, 15, (0, 0), (19, 14), True, output, "SEED=42\n"), encoding="utf-8")
            run_program(ctx, directory, [str(config)], max(timeout, 20))
            outputs.append(output.read_text(errors="replace") if output.is_file() else None)
    if None in outputs:
        return PyOutcome(False, "no OUTPUT_FILE written with SEED=42")
    return PyOutcome(outputs[0] == outputs[1], "" if outputs[0] == outputs[1] else
                     "SEED=42 twice gave two different mazes (if your seed key has another name, check it yourself)",
                     input_desc="SEED=42, two runs")


def _quits(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """At the end of input (stdin closed) the display stops without a traceback."""
    with tempfile.TemporaryDirectory(prefix="ftorture-maze-") as tmp:
        config = Path(tmp) / "config.txt"
        config.write_text(config_text(20, 15, (0, 0), (19, 14), True, Path(tmp) / "out.txt"), encoding="utf-8")
        status, stdout, stderr = run_program(ctx, directory, [str(config)], 10)
    if status == 124:
        return PyOutcome(False, "the interactive display does not stop at the end of input (stdin closed)",
                         timed_out=True)
    if "Traceback (most recent call last)" in stderr:
        return PyOutcome(False, "crashes at the end of input: " + stderr.strip().splitlines()[-1])
    return PyOutcome(True)


# ---- the reusable package ----------------------------------------------------
def _packages(directory: Path) -> list[Path]:
    return sorted(p for p in directory.iterdir() if p.is_file() and p.name.startswith("mazegen-")
                  and (p.name.endswith(".whl") or p.name.endswith(".tar.gz")))


def _package_installs(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    found = _packages(directory)
    if not found:
        return PyOutcome(False, "no mazegen-*.whl or mazegen-*.tar.gz at the root of the repository")
    wheel = next((p for p in found if p.name.endswith(".whl")), found[0])
    with tempfile.TemporaryDirectory(prefix="ftorture-mazegen-") as tmp:
        result = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-deps", "--no-index",
                                 "--no-build-isolation", "--target", tmp, str(wheel)], capture_output=True,
                                text=True, timeout=120, check=False, env={**ctx.env, "PIP_NO_INPUT": "1"})
        if result.returncode:
            return PyOutcome(False, f"pip install {wheel.name} failed", actual=(result.stderr or result.stdout)[-400:])
        modules = sorted({p.stem if p.suffix == ".py" else p.name for p in Path(tmp).iterdir()
                          if (p.suffix == ".py" or (p / "__init__.py").is_file()) and not p.name.endswith("-info")})
        if not modules:
            return PyOutcome(False, f"{wheel.name} installs no Python module")
        code = ("import importlib, inspect, sys\nsys.path.insert(0, sys.argv[1])\nfound = []\n"
                "for name in sys.argv[2:]:\n    mod = importlib.import_module(name)\n"
                "    found += [n for n, c in vars(mod).items() if inspect.isclass(c)]\n"
                "    for sub in getattr(mod, '__all__', []):\n        pass\nprint(','.join(found))\n")
        status, stdout, stderr = run_python_subprocess(ctx, [sys.executable, "-c", code, tmp, *modules],
                                                       cwd=Path(tmp), timeout=30)
    if status:
        return PyOutcome(False, f"importing {', '.join(modules)} from the package failed",
                         actual=stderr.strip()[-400:])
    if not stdout.strip():
        return PyOutcome(False, f"the package ({', '.join(modules)}) exposes no class (the MazeGenerator)")
    return PyOutcome(True, f"modules {', '.join(modules)}")


# ---- checks ------------------------------------------------------------------
def _python_files(directory: Path, ignore_hidden: bool) -> list[str]:
    return sorted(p.relative_to(directory).as_posix() for p in project_files(directory, ignore_hidden=ignore_hidden)
                  if p.suffix == ".py" and p.is_file() and not SKIP_DIRS & set(p.relative_to(directory).parts))


def _default_config(directory: Path) -> Path | None:
    keys = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
    candidates = [directory / "config.txt", *sorted(p for p in directory.iterdir() if p.is_file()
                                                    and p.suffix in (".txt", ".cfg", ".conf", ".ini", ""))]
    for path in candidates:
        try:
            text = path.read_text(errors="replace") if path.is_file() and path.stat().st_size < 100_000 else ""
        except OSError:
            continue
        if all(re.search(rf"^\s*{key}\s*=", text, re.M) for key in keys):
            return path
    return None


def amazing_checks(ctx: Context) -> None:
    session = CheckSession(ctx)
    report = session.report
    directory = ctx.options.directory
    try:
        report.section("STRUCTURE")
        missing = [name for name in ("a_maze_ing.py", "Makefile", "README.md", "LICENSE.md", ".gitignore")
                   if not (directory / name).is_file()]
        session.check("KO" if missing else "OK", "Required files", "Fichiers attendus",
                      "missing: " + ", ".join(missing) if missing else "a_maze_ing.py, Makefile, README, LICENSE.md, "
                      ".gitignore", "absents : " + ", ".join(missing) if missing else
                      "a_maze_ing.py, Makefile, README, LICENSE.md, .gitignore")
        config = _default_config(directory)
        session.check("OK" if config else "KO", "Default config", "Config par défaut",
                      config.name if config else "no file with the 6 mandatory KEY=VALUE lines",
                      config.name if config else "aucun fichier avec les 6 clés obligatoires")
        makefile = (directory / "Makefile").read_text(errors="replace") if (directory / "Makefile").is_file() else ""
        rules = [rule for rule in ("install", "run", "debug", "clean", "lint")
                 if not re.search(rf"^{rule}\s*:", makefile, re.M)]
        session.check("KO" if rules else "OK", "Makefile rules", "Règles Makefile",
                      "missing: " + ", ".join(rules) if rules else "install run debug clean lint",
                      "manquantes : " + ", ".join(rules) if rules else "install run debug clean lint", soft=True)
        if makefile:
            status, dry = session.capture(["make", "--no-print-directory", "-n", "lint"], cwd=directory,
                                          name="make-lint")
            absent = [flag for flag in ("flake8", "mypy", *LINT_FLAGS) if flag not in dry]
            session.check("KO" if absent or status else "OK", "make lint", "make lint",
                          "missing: " + ", ".join(absent) if absent else "flake8 . + mypy with the subject's flags",
                          "manquant : " + ", ".join(absent) if absent else "flake8 . + mypy avec les flags du sujet",
                          soft=True)
        build = [name for name in ("pyproject.toml", "setup.py", "setup.cfg") if (directory / name).is_file()]
        packages = _packages(directory)
        session.check("OK" if packages and build else "KO", "mazegen package", "Paquet mazegen",
                      f"{', '.join(p.name for p in packages) or 'no mazegen-*.whl / .tar.gz'}; "
                      f"{', '.join(build) or 'nothing to rebuild it (pyproject.toml / setup.py)'}",
                      f"{', '.join(p.name for p in packages) or 'pas de mazegen-*.whl / .tar.gz'} ; "
                      f"{', '.join(build) or 'rien pour le reconstruire (pyproject.toml / setup.py)'}")
        license_text = (directory / "LICENSE.md").read_text(errors="replace") if (directory / "LICENSE.md").is_file() \
            else ""
        session.check("OK" if len(license_text.strip()) > 100 else "WARN", "LICENSE.md", "LICENSE.md",
                      "license text present" if len(license_text.strip()) > 100 else "missing or nearly empty",
                      "texte de licence présent" if len(license_text.strip()) > 100 else "absente ou presque vide")
        check_readme(session, algorithm=True)
        readme = (directory / "README.md").read_text(errors="replace") if (directory / "README.md").is_file() else ""
        wanted = (("config format", r"OUTPUT_FILE"), ("reusable module", r"reus|réutilis|mazegen"),
                  ("team / roles", r"role|rôle|team|équipe"), ("AI usage", r"\bAI\b|\bIA\b|ChatGPT|Claude|LLM"))
        absent_parts = [label for label, pattern in wanted if not re.search(pattern, readme, re.I)]
        session.check("WARN" if absent_parts else "OK", "README (A-Maze-ing)", "README (A-Maze-ing)",
                      "missing: " + ", ".join(absent_parts) if absent_parts else
                      "config format, reusable module, team, AI usage",
                      "manquant : " + ", ".join(absent_parts) if absent_parts else
                      "format de config, module réutilisable, équipe, usage de l'IA")

        report.section(session.text("STYLE & TYPING", "STYLE & TYPAGE"))
        files = _python_files(directory, ctx.options.ignore_hidden)
        check_flake8(session, files)
        if not ctx.options.norm or not shutil.which("mypy"):
            session.check("SKIP", "mypy", "mypy", "disabled or not installed", "désactivé ou non installé")
        elif files:
            cache = str(session.directory / "mypy_cache")
            status, output = session.capture(["mypy", *LINT_FLAGS, "--cache-dir", cache, "--no-error-summary",
                                              *files], cwd=directory, name="mypy")
            errors = [line for line in output.splitlines() if ": error:" in line]
            session.check("KO" if errors or status not in (0, 1) else "OK", "mypy (lint flags)",
                          "mypy (flags du lint)", f"{len(errors)} errors" if errors else "no error",
                          f"{len(errors)} erreurs" if errors else "aucune erreur", soft=True)
            session.details(errors, 8)
            status, output = session.capture(["mypy", "--strict", "--ignore-missing-imports", "--cache-dir", cache,
                                              "--no-error-summary", *files], cwd=directory, name="mypy-strict")
            errors = [line for line in output.splitlines() if ": error:" in line]
            session.check("WARN" if errors else "OK", "mypy --strict (optional)", "mypy --strict (facultatif)",
                          f"{len(errors)} errors" if errors else "no error",
                          f"{len(errors)} erreurs" if errors else "aucune erreur")
        undocumented, bare_open = [], []
        for rel in files:
            try:
                tree = ast.parse((directory / rel).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, SyntaxError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                        and ast.get_docstring(node) is None:
                    undocumented.append(f"{rel}:{node.lineno} {node.name}")
            with_calls = {id(item.context_expr) for node in ast.walk(tree) if isinstance(node, ast.With)
                          for item in node.items}
            bare_open += [f"{rel}:{node.lineno}" for node in ast.walk(tree) if isinstance(node, ast.Call)
                          and isinstance(node.func, ast.Name) and node.func.id == "open"
                          and id(node) not in with_calls]
        session.check("KO" if undocumented else "OK", "Docstrings (PEP 257)", "Docstrings (PEP 257)",
                      f"{len(undocumented)} function(s) / class(es) without one" if undocumented
                      else "every function and class", f"{len(undocumented)} fonction(s) / classe(s) sans"
                      if undocumented else "chaque fonction et classe", soft=True)
        session.details(undocumented, 8)
        session.check("WARN" if bare_open else "OK", "Context managers", "Context managers",
                      f"open() outside a with: {len(bare_open)}" if bare_open else "every open() in a with",
                      f"open() hors d'un with : {len(bare_open)}" if bare_open else "chaque open() dans un with")
        session.details(bare_open, 4)
        trees = {}
        for rel in files:
            try:
                trees[rel] = ast.parse((directory / rel).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, SyntaxError):
                continue
        check_uncalled(session, trees)
    finally:
        report.write(ctx.checks_file)


@dataclass(frozen=True)
class AmazingProject(PythonProject):
    default_timeout: int = 20

    def matches(self, directory: Path, *, ignore_hidden: bool = False) -> bool:
        return (directory / "a_maze_ing.py").is_file()

    def checks(self, ctx: Context) -> None:
        amazing_checks(ctx)


MAIN = "a_maze_ing.py"
SUITES: tuple[PySuite, ...] = (
    PySuite("errors", "errors (config)", (MAIN,), aliases=("error", "config"), cases=(
        PyTestCase("no argument", "aucun argument", _error_case(None)),
        PyTestCase("config file missing", "config absente", _error_case("MISSING")),
        PyTestCase("bad syntax", "mauvaise syntaxe", _error_case(_base(WIDTH="abc") + "garbage line\n")),
        PyTestCase("mandatory key missing", "clé obligatoire absente", _error_case(_base(EXIT="-"))),
        PyTestCase("entry outside the maze", "entrée hors du labyrinthe", _error_case(_base(ENTRY="50,50"))),
        PyTestCase("entry = exit", "entrée = sortie", _error_case(_base(EXIT="0,0"))),
        PyTestCase("size 0 / negative", "taille 0 / négative", _error_case(_base(WIDTH="0", HEIGHT="-3"))),
        PyTestCase("PERFECT not a boolean", "PERFECT pas un booléen", _error_case(_base(PERFECT="maybe"))),
    )),
    PySuite("perfect", "PERFECT=True", (MAIN,), aliases=("p",), cases=(
        PyTestCase("20x15", "20x15", _maze_case(20, 15, (0, 0), (19, 14), True)),
        PyTestCase("30x20, inner entry / exit", "30x20, entrée / sortie intérieures",
                   _maze_case(30, 20, (5, 3), (25, 17), True)),
        PyTestCase("40x8, 3 runs", "40x8, 3 lancements", _maze_case(40, 8, (39, 0), (0, 7), True, runs=3)),
        PyTestCase("6x5 (too small for 42)", "6x5 (trop petit pour 42)", _maze_case(6, 5, (0, 0), (5, 4), True)),
        PyTestCase("80x60", "80x60", _maze_case(80, 60, (0, 0), (79, 59), True, timeout=60)),
    )),
    PySuite("pacman", "PERFECT=False (Pac-Man)", (MAIN,), aliases=("pac",), cases=(
        PyTestCase("20x15", "20x15", _maze_case(20, 15, (0, 0), (19, 14), False)),
        PyTestCase("31x21, 3 runs", "31x21, 3 lancements", _maze_case(31, 21, (0, 0), (30, 20), False, runs=3)),
        PyTestCase("40x8", "40x8", _maze_case(40, 8, (2, 1), (37, 6), False)),
        PyTestCase("24x18", "24x18", _maze_case(24, 18, (23, 17), (0, 0), False)),
    )),
    PySuite("more", "seed, display, package", (MAIN,), aliases=("package", "seed"), cases=(
        PyTestCase("same SEED, same maze", "même SEED, même labyrinthe", _reproducible, speculative=True),
        PyTestCase("display stops at end of input", "l'affichage s'arrête en fin d'entrée", _quits,
                   speculative=True),
        PyTestCase("mazegen package installs", "le paquet mazegen s'installe", _package_installs),
    )),
)

PROJECT = AmazingProject(
    key="amazing",
    name="A-Maze-ing",
    header="",
    subject="2.3",
    aliases=("a-maze-ing", "a_maze_ing", "maze"),
    specs=(ExerciseSpec("amazing", "", (MAIN,)),),
    suites=SUITES,
)
