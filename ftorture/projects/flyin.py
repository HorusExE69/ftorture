"""Fly-in (v3.1): route a fleet of drones through a graph of zones.

The program runs as `python3 <main script> <map>` (the script is read from
`make -n run`, else main.py / fly_in.py ...), stdin closed and no $DISPLAY:
the visual part may fail once the turns are printed, that is not an error
here. Only the lines made of `D<ID>-<zone>` / `D<ID>-<zoneA>-<zoneB>`
tokens (ANSI colours removed) are the simulation; an independent judge
replays them with the subject's rules:

- a drone moves to an adjacent zone, never a blocked one; a restricted zone
  costs 2 turns: first `D<ID>-<from>-<to>` (on the connection), then the
  zone on the very next turn (no waiting on a connection);
- after each turn a zone holds at most max_drones (1 by default; the start
  and the end have no limit), a connection carries at most
  max_link_capacity drones (moving across it, or entering it towards a
  restricted zone); a place freed this turn is usable this turn;
- every drone is delivered to the end, each drone moves at most once a turn,
  delivered drones are no longer listed.

The 10 maps shipped with the subject are in data/flyin/: valid on every one
and at most 1.25 x the optimum on the 9 easy / medium / hard maps
(required), the exact optimum is a ▲ (bonus), the challenger map is a ▲.
Maps written by the tester cover restricted queues, blocked shortcuts,
capacities, ignored max_drones on start / end, 100 drones; parsing errors
must stop with a clear message naming the line (▲ for the line), and an
unsolvable map must be reported, never a traceback nor an endless run.
"""
import ast
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
import math
import re
import shutil
import subprocess

from .amazing import LINT_FLAGS, MISSING_MODULE, _python_files, pythons
from .python import PyOutcome, PySuite, PyTestCase, PythonProject
from ..checks import CheckSession
from ..runtime import Context
from ..subject.common import check_readme
from ..subject.python import ExerciseSpec, check_flake8, check_uncalled

OPTIMA = {
    "easy/01_linear_path.txt": 4, "easy/02_simple_fork.txt": 4, "easy/03_basic_capacity.txt": 4,
    "medium/01_dead_end_trap.txt": 8, "medium/02_circular_loop.txt": 10, "medium/03_priority_puzzle.txt": 6,
    "hard/01_maze_nightmare.txt": 13, "hard/02_capacity_hell.txt": 16, "hard/03_ultimate_challenge.txt": 26,
}
CHALLENGER = ("challenger/01_the_impossible_dream.txt", 43)
FORBIDDEN = ("networkx", "graphlib", "igraph", "rustworkx", "graph_tool", "scipy.sparse.csgraph", "pathfinding",
             "dijkstar", "pygraph", "graphs")
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
TOKEN = re.compile(r"D(\d+)-(\S+)")
DISPLAY_HINT = re.compile(r"pygame|tkinter|TclError|display|video|SDL|Xlib|no available video|curses", re.I)


# ---- the map ---------------------------------------------------------------------
@dataclass
class Zone:
    name: str
    kind: str = "normal"
    capacity: int = 1


@dataclass
class FlyMap:
    drones: int = 0
    zones: dict[str, Zone] = field(default_factory=dict)
    start: str = ""
    end: str = ""
    links: dict[frozenset[str], int] = field(default_factory=dict)


def _meta(text: str) -> dict[str, str]:
    match = re.search(r"\[(.*)\]", text)
    return dict(item.split("=", 1) for item in match.group(1).split() if "=" in item) if match else {}


def parse_map(text: str) -> FlyMap:
    """The tester's own reading of a (valid) map file."""
    fly = FlyMap()
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, rest = (part.strip() for part in line.split(":", 1))
        meta = _meta(rest)
        if key == "nb_drones":
            fly.drones = int(rest)
        elif key in ("start_hub", "end_hub", "hub"):
            name = rest.split()[0]
            fly.zones[name] = Zone(name, meta.get("zone", "normal"), int(meta.get("max_drones", "1")))
            if key == "start_hub":
                fly.start = name
            elif key == "end_hub":
                fly.end = name
        elif key == "connection":
            a, b = rest.split()[0].split("-", 1)
            fly.links[frozenset((a, b))] = int(meta.get("max_link_capacity", "1"))
    return fly


def simulation_lines(stdout: str) -> list[str]:
    """The lines made only of D<ID>-<target> tokens."""
    lines = []
    for raw in ANSI.sub("", stdout).splitlines():
        tokens = raw.split()
        if tokens and all(TOKEN.fullmatch(token) for token in tokens):
            lines.append(" ".join(tokens))
    return lines


def judge(fly: FlyMap, lines: list[str]) -> tuple[list[str], int]:
    """Replay the turns: (problems, turns). Stops at the first wrong turn."""
    pos = {drone: fly.start for drone in range(1, fly.drones + 1)}
    transit: dict[int, tuple[frozenset[str], str]] = {}
    delivered: set[int] = set()
    for turn, line in enumerate(lines, 1):
        problems: list[str] = []
        moves: dict[int, str] = {}
        for token in line.split():
            match = TOKEN.fullmatch(token)
            assert match
            drone, target = int(match.group(1)), match.group(2)
            if not 1 <= drone <= fly.drones:
                problems.append(f"D{drone} does not exist ({fly.drones} drones)")
            elif drone in delivered:
                problems.append(f"D{drone} moves after being delivered")
            elif drone in moves:
                problems.append(f"D{drone} moves twice")
            else:
                moves[drone] = target
        for drone, (_, dest) in transit.items():
            if drone not in moves:
                problems.append(f"D{drone} waits on the connection to {dest}: it must arrive this turn")
        load: Counter[frozenset[str]] = Counter()
        new_pos = dict(pos)
        new_transit: dict[int, tuple[frozenset[str], str]] = {}
        for drone, target in moves.items():
            if drone in transit:
                link, dest = transit[drone]
                if target != dest:
                    problems.append(f"D{drone}-{target}: on the connection to {dest}, it must arrive there")
                new_pos[drone] = dest
                continue
            here = pos[drone]
            if "-" in target:
                a, b = target.split("-", 1)
                link = frozenset((a, b))
                if link not in fly.links or here not in link or a == b:
                    problems.append(f"D{drone}-{target}: no connection {target} from {here}")
                    continue
                dest = b if a == here else a
                if fly.zones[dest].kind != "restricted":
                    problems.append(f"D{drone}-{target}: a connection is shown only towards a restricted zone "
                                    f"({dest} is {fly.zones[dest].kind}): D{drone}-{dest}")
                    continue
                load[link] += 1
                new_transit[drone] = (link, dest)
                del new_pos[drone]
                continue
            zone = fly.zones.get(target)
            link = frozenset((here, target))
            if zone is None:
                problems.append(f"D{drone}-{target}: no zone {target}")
            elif link not in fly.links:
                problems.append(f"D{drone}-{target}: {target} is not connected to {here}")
            elif zone.kind == "blocked":
                problems.append(f"D{drone}-{target}: {target} is blocked")
            elif zone.kind == "restricted":
                problems.append(f"D{drone}-{target}: the restricted zone {target} takes 2 turns "
                                f"(D{drone}-{here}-{target} first)")
            else:
                load[link] += 1
                new_pos[drone] = target
        occupancy = Counter(zone for zone in new_pos.values() if zone not in (fly.start, fly.end))
        for zone, count in occupancy.items():
            if count > fly.zones[zone].capacity:
                problems.append(f"{zone} holds {count} drones, max_drones={fly.zones[zone].capacity}")
        for link, count in load.items():
            if count > fly.links[link]:
                problems.append(f"{'-'.join(sorted(link))} carries {count} drones, "
                                f"max_link_capacity={fly.links[link]}")
        if problems:
            return [f"turn {turn} ({line[:80]}): " + "; ".join(problems[:2])], turn
        pos = {drone: zone for drone, zone in new_pos.items() if zone != fly.end}
        delivered |= {drone for drone, zone in new_pos.items() if zone == fly.end}
        transit = new_transit
    left = fly.drones - len(delivered)
    if left:
        return [f"{left} drone(s) not delivered after {len(lines)} turns"], len(lines)
    return [], len(lines)


# ---- running the program ---------------------------------------------------------
_ENTRY: dict[Path, str | None] = {}
_PY: dict[Path, str] = {}
_RUNS: dict[tuple[str, str], tuple[int, str, str]] = {}


def entry(directory: Path) -> str | None:
    """The main script: the .py that `make run` starts, else a usual name."""
    if directory in _ENTRY:
        return _ENTRY[directory]
    found = None
    if (directory / "Makefile").is_file():
        dry = subprocess.run(["make", "--no-print-directory", "-n", "run"], cwd=directory, capture_output=True,
                             text=True, check=False, timeout=30).stdout
        for name in re.findall(r"([\w./-]+\.py)\b", dry):
            if (directory / name).is_file():
                found = name
                break
    if found is None:
        for name in ("fly_in.py", "flyin.py", "fly-in.py", "main.py", "Fly_in.py", "run.py"):
            if (directory / name).is_file():
                found = name
                break
    _ENTRY[directory] = found
    return found


def _stream(ctx: Context, cmd: list[str], cwd: Path, timeout: int,
            fly: FlyMap | None) -> tuple[int, str, str]:
    """Run, reading the output as it comes. With `fly`: once every drone is
    delivered, the program is stopped (a window loop never ends by itself)
    and counts as finished (status 0)."""
    import os
    import selectors
    import signal
    import time
    env = {**ctx.env, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg",
           "PYTHONUNBUFFERED": "1",
           "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy", "PYGAME_HIDE_SUPPORT_PROMPT": "1"}
    for name in ("DISPLAY", "WAYLAND_DISPLAY", "PYTHONPATH"):
        env.pop(name, None)
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, start_new_session=True)
    chunks: dict[str, list[bytes]] = {"out": [], "err": []}
    selector = selectors.DefaultSelector()
    assert proc.stdout and proc.stderr
    selector.register(proc.stdout, selectors.EVENT_READ, "out")
    selector.register(proc.stderr, selectors.EVENT_READ, "err")
    deadline = time.monotonic() + timeout
    done_at: float | None = None
    status: int | None = None
    try:
        while selector.get_map():
            now = time.monotonic()
            if now > deadline or (done_at is not None and now > done_at):
                break
            for key, _ in selector.select(timeout=0.2):
                data = os.read(key.fileobj.fileno(), 65536)  # type: ignore[union-attr]
                if not data:
                    selector.unregister(key.fileobj)
                    continue
                chunks[key.data].append(data)
                if key.data == "out" and fly is not None and done_at is None:
                    lines = simulation_lines(b"".join(chunks["out"]).decode("utf-8", "replace"))
                    problems, _ = judge(fly, lines)
                    if not problems:
                        done_at = time.monotonic() + 0.5       # the end of the output, then stop
        if proc.poll() is None and not selector.get_map():
            proc.wait(timeout=max(0.1, min(deadline, done_at or deadline) - time.monotonic()))
    except subprocess.TimeoutExpired:
        pass
    finally:
        status = proc.poll()
        if status is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            status = 0 if done_at is not None else 124
        selector.close()
        proc.stdout.close()
        proc.stderr.close()
    return status, b"".join(chunks["out"]).decode("utf-8", "replace"), \
        b"".join(chunks["err"]).decode("utf-8", "replace")


def run_program(ctx: Context, directory: Path, args: list[str], timeout: int,
                fly: FlyMap | None = None) -> tuple[int, str, str]:
    """python3 <script> ARGS from the project, stdin closed, no $DISPLAY;
    with the map: stopped once every drone is delivered."""
    script = entry(directory)
    if script is None:
        return 2, "", "no main script found (make -n run, main.py, fly_in.py)"
    key = (str(directory), "\0".join(args))
    if key in _RUNS:
        return _RUNS[key]
    candidates = [_PY[directory]] if directory in _PY else pythons(directory)
    result = (2, "", "no python3")
    for python in candidates:
        result = _stream(ctx, [python, script, *args], directory, timeout, fly)
        if not MISSING_MODULE.search(result[1] + result[2]):
            _PY[directory] = python
            break
    _RUNS[key] = result
    return result


def _crash(status: int, stdout: str, stderr: str, shown: str, timeout: int, lines: list[str]) -> PyOutcome | None:
    if status == 124:
        return PyOutcome(False, f"timeout ({timeout}s): an endless run?", input_desc=shown, timed_out=True)
    missing = MISSING_MODULE.search(stdout + stderr)
    if missing and not lines:
        return PyOutcome(False, f"module {missing.group(1)!r} missing: make install", input_desc=shown)
    if "Traceback" in stderr:
        tail = stderr.strip().splitlines()[-1]
        # the window cannot open here ($DISPLAY unset): fine once the turns are printed
        if lines and DISPLAY_HINT.search(stderr):
            return None
        return PyOutcome(False, f"traceback: {tail}", input_desc=shown, actual=stderr.strip()[-400:])
    return None


# ---- maps of the subject ---------------------------------------------------------
def _subject_map(rel: str, optimum: int, *, required: bool = True):
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        path = ctx.root / "data/flyin" / rel
        fly = parse_map(path.read_text(encoding="utf-8"))
        shown = f"python3 {entry(directory) or 'main.py'} {rel}  ({fly.drones} drones, optimum {optimum})"
        status, out, err = run_program(ctx, directory, [str(path)], max(timeout, 30), fly)
        lines = simulation_lines(out)
        crash = _crash(status, out, err, shown, timeout, lines)
        if crash:
            return crash
        if not lines:
            hint = " (it needs a display? print the turns before opening the window)" \
                if DISPLAY_HINT.search(err) else ""
            return PyOutcome(False, "no simulation line (D<ID>-<zone> tokens)" + hint, input_desc=shown,
                             actual=(ANSI.sub("", out).strip() or err.strip())[-400:])
        problems, turns = judge(fly, lines)
        if problems:
            return PyOutcome(False, problems[0], input_desc=shown, actual="\n".join(lines[:12]))
        limit = math.floor(optimum * 1.25)
        if required and turns > limit:
            return PyOutcome(False, f"{turns} turns: at most {limit} (1.25 x the optimum {optimum})",
                             input_desc=shown)
        if not required and turns > limit:
            return PyOutcome(False, f"{turns} turns (optimum {optimum})", input_desc=shown)
        return PyOutcome(True, f"{turns} turns (optimum {optimum})", input_desc=shown)
    return runner


def _optimum_everywhere(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """The bonus: the exact optimum on the 9 maps."""
    off = []
    for rel, optimum in OPTIMA.items():
        path = ctx.root / "data/flyin" / rel
        fly = parse_map(path.read_text(encoding="utf-8"))
        status, out, _ = run_program(ctx, directory, [str(path)], max(timeout, 30), fly)
        problems, turns = judge(fly, simulation_lines(out))
        if problems or turns != optimum:
            off.append(f"{Path(rel).stem}: {'invalid' if problems else turns} / {optimum}")
    return PyOutcome(not off, "not the optimum on " + ", ".join(off[:4]) if off else "",
                     input_desc="the 9 easy, medium and hard maps")


# ---- maps written by the tester -------------------------------------------------
def _write(ctx: Context, name: str, text: str) -> Path:
    folder = ctx.build / "flyin-maps"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.txt"
    path.write_text(text, encoding="utf-8")
    return path


def _own_map(name: str, text: str, optimum: int | None = None, desc: str = ""):
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        path = _write(ctx, name, text)
        fly = parse_map(text)
        shown = f"python3 {entry(directory) or 'main.py'} {name}.txt  ({desc or f'{fly.drones} drones'})"
        status, out, err = run_program(ctx, directory, [str(path)], max(timeout, 30), fly)
        lines = simulation_lines(out)
        crash = _crash(status, out, err, shown, timeout, lines)
        if crash:
            return crash
        if not lines:
            return PyOutcome(False, "no simulation line (D<ID>-<zone> tokens)", input_desc=shown,
                             actual=(ANSI.sub("", out).strip() or err.strip())[-400:])
        problems, turns = judge(fly, lines)
        if problems:
            return PyOutcome(False, problems[0], input_desc=shown, actual="\n".join(lines[:12]))
        if optimum is not None and turns > math.floor(optimum * 1.25):
            return PyOutcome(False, f"{turns} turns, optimum {optimum}", input_desc=shown)
        return PyOutcome(True, input_desc=shown)
    return runner


def _wide(drones: int) -> str:
    return (f"nb_drones: {drones}\nstart_hub: s 0 0\nend_hub: g 4 0\n"
            "hub: a1 1 1\nhub: a2 2 1\nhub: b1 1 -1\nhub: b2 2 -1\n"
            "connection: s-a1\nconnection: a1-a2\nconnection: a2-g\n"
            "connection: s-b1\nconnection: b1-b2\nconnection: b2-g\n")


OWN_MAPS = (
    ("one drone", "un drone", "one_drone", "nb_drones: 1\nstart_hub: s 0 0\nhub: a 1 0\nend_hub: g 2 0\n"
     "connection: s-a\nconnection: a-g\n", 2, ""),
    ("restricted zones: 2 turns, queue", "zones restricted : 2 tours, file d'attente", "restricted_queue",
     "nb_drones: 2\nstart_hub: s 0 0\nhub: r 1 0 [zone=restricted]\nend_hub: g 2 0\n"
     "connection: s-r [max_link_capacity=1]\nconnection: r-g\n", 4, "the subject's queue example"),
    ("blocked shortcut avoided", "raccourci bloqué évité", "blocked_shortcut",
     "nb_drones: 3\nstart_hub: s 0 0\nhub: x 1 0 [zone=blocked]\nhub: a 0 1\nhub: b 1 1\nhub: c 2 1\n"
     "end_hub: g 2 0\nconnection: s-x\nconnection: x-g\nconnection: s-a\nconnection: a-b\n"
     "connection: b-c\nconnection: c-g\n", 6, "s-x-g is blocked"),
    ("zone and link capacity", "capacité de zone et de lien", "capacities",
     "nb_drones: 4\nstart_hub: s 0 0\nhub: a 1 0 [max_drones=2]\nend_hub: g 2 0\n"
     "connection: s-a [max_link_capacity=2]\nconnection: a-g [max_link_capacity=2]\n", 3, "max_drones=2"),
    ("max_drones ignored on start / end", "max_drones ignoré sur start / end", "start_end_capacity",
     "# max_drones on start_hub / end_hub is ignored (not an error)\n\nnb_drones: 3\n"
     "start_hub: s 0 0 [max_drones=1 color=green]\n"
     "hub: a 1 0 [color=red max_drones=3 zone=priority]\nend_hub: g 2 0 [max_drones=1]\n"
     "connection: s-a [max_link_capacity=3]\nconnection: a-g [max_link_capacity=3]\n", 2,
     "tags in any order, comments"),
    ("restricted chain and priority", "chaîne restricted et priority", "restricted_chain",
     "nb_drones: 4\nstart_hub: s 0 0\nhub: r1 1 0 [zone=restricted max_drones=2]\n"
     "hub: r2 2 0 [zone=restricted max_drones=2]\nhub: p1 1 1 [zone=priority]\nhub: p2 2 1 [zone=priority]\n"
     "hub: p3 3 1 [zone=priority]\nhub: p4 4 1 [zone=priority]\nend_hub: g 3 0\n"
     "connection: s-r1 [max_link_capacity=2]\nconnection: r1-r2 [max_link_capacity=2]\n"
     "connection: r2-g [max_link_capacity=2]\nconnection: s-p1\nconnection: p1-p2\nconnection: p2-p3\n"
     "connection: p3-p4\nconnection: p4-g\n", None, "restricted vs priority path"),
    ("100 drones", "100 drones", "hundred_drones", _wide(100), 52, "2 paths of 3"),
)


# ---- errors ----------------------------------------------------------------------
VALID = ["nb_drones: 2", "start_hub: s 0 0", "hub: a 1 0", "end_hub: g 2 0", "connection: s-a", "connection: a-g"]


def _bad(index: int, line: str | None, *, insert: bool = False) -> tuple[str, int]:
    """VALID with its line `index` (0-based) replaced, inserted or removed;
    returns (text, the 1-based number of the wrong line)."""
    lines = list(VALID)
    if line is None:
        del lines[index]
    elif insert:
        lines.insert(index, line)
    else:
        lines[index] = line
    return "\n".join(lines) + "\n", index + 1


ERRORS = (
    ("nb_drones missing", "nb_drones absent", *_bad(0, None)),
    ("nb_drones: 0", "nb_drones: 0", *_bad(0, "nb_drones: 0")),
    ("nb_drones: abc", "nb_drones: abc", *_bad(0, "nb_drones: abc")),
    ("two start_hub", "deux start_hub", *_bad(3, "start_hub: t 5 5", insert=True)),
    # a missing end_hub is a whole-file error: no line to name
    ("no end_hub", "pas de end_hub", _bad(3, "hub: g 2 0")[0], 0),
    ("duplicate zone", "zone en double", *_bad(3, "hub: a 7 7", insert=True)),
    ("coordinate not an integer", "coordonnée non entière", *_bad(2, "hub: a 1.5 x")),
    ("dash in a zone name", "tiret dans un nom de zone", *_bad(2, "hub: a-b 1 0")),
    ("connection to an unknown zone", "connexion vers une zone inconnue", *_bad(5, "connection: a-nowhere")),
    ("duplicate connection a-b / b-a", "connexion en double a-b / b-a",
     *_bad(6, "connection: g-a", insert=True)),
    ("invalid zone type", "type de zone invalide", *_bad(2, "hub: a 1 0 [zone=lava]")),
    ("max_drones=0", "max_drones=0", *_bad(2, "hub: a 1 0 [max_drones=0]")),
    ("max_link_capacity=-1", "max_link_capacity=-1", *_bad(4, "connection: s-a [max_link_capacity=-1]")),
    ("broken metadata", "métadonnées cassées", *_bad(2, "hub: a 1 0 [zone=normal")),
    ("unknown line", "ligne inconnue", *_bad(3, "teleporter: s g", insert=True)),
)

UNSOLVABLE = (
    ("disconnected graph", "graphe déconnecté", "nb_drones: 2\nstart_hub: s 0 0\nhub: a 1 0\nhub: b 5 0\n"
     "end_hub: g 6 0\nconnection: s-a\nconnection: b-g\n"),
    ("only path through a blocked zone", "seul chemin par une zone bloquée",
     "nb_drones: 2\nstart_hub: s 0 0\nhub: x 1 0 [zone=blocked]\nend_hub: g 2 0\n"
     "connection: s-x\nconnection: x-g\n"),
)


def _rejects(ctx: Context, directory: Path, timeout: int, name: str, text: str | None,
             args: list[str] | None = None) -> tuple[PyOutcome | None, str]:
    """Run on a map that must be refused: (failure or None, its output)."""
    if args is None:
        args = [str(_write(ctx, name, text or ""))]
    shown = f"python3 {entry(directory) or 'main.py'} {' '.join(Path(a).name for a in args) or '(no argument)'}"
    status, out, err = run_program(ctx, directory, args, timeout)
    output = ANSI.sub("", out + err)
    if status == 124:
        return PyOutcome(False, f"timeout ({timeout}s): the program never stops", input_desc=shown,
                         timed_out=True), output
    if "Traceback" in err:
        return PyOutcome(False, f"traceback instead of a clear message: {err.strip().splitlines()[-1]}",
                         input_desc=shown, actual=err.strip()[-300:]), output
    if simulation_lines(out):
        return PyOutcome(False, "the simulation ran: the map must be refused", input_desc=shown,
                         actual="\n".join(simulation_lines(out)[:4])), output
    if not re.search(r"error|invalid|erreur|cannot|can't|unable|no path|unreachable|impossible|missing|"
                     r"duplicate|unknown|must|expected|not |usage", output, re.I):
        return PyOutcome(False, "no error message", input_desc=shown, actual=output.strip()[-300:]), output
    return None, output


def _error_case(name: str, text: str, line: int):
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        failure, _ = _rejects(ctx, directory, timeout, name, text)
        return failure or PyOutcome(True)
    return runner


def _error_lines(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """"a clear error message indicating the line and cause"."""
    missed = []
    for index, (en, _fr, text, line) in enumerate(ERRORS):
        failure, output = _rejects(ctx, directory, timeout, f"error_{index}", text)
        if line and failure is None and not re.search(rf"(?<![\d.]){line}(?![\d.])", output):
            missed.append(f"{en} (line {line})")
    return PyOutcome(not missed, "the message does not name the line: " + ", ".join(missed[:3]) if missed else "",
                     input_desc="every parsing error of this suite")


def _unsolvable(name: str, text: str):
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        failure, _ = _rejects(ctx, directory, timeout, name, text)
        return failure or PyOutcome(True)
    return runner


def _usage(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    for args in ([], [str(ctx.build / "flyin-maps" / "does_not_exist.txt")]):
        failure, _ = _rejects(ctx, directory, timeout, "", None, args)
        if failure:
            return failure
    return PyOutcome(True)


# ---- checks ----------------------------------------------------------------------
def _module_functions(directory: Path, files: list[str]) -> list[str]:
    """"completely object-oriented": functions outside any class (main() aside)."""
    found = []
    for rel in files:
        try:
            tree = ast.parse((directory / rel).read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError):
            continue
        found += [f"{rel}:{node.lineno} {node.name}()" for node in tree.body
                  if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name != "main"]
    return found


def flyin_checks(ctx: Context) -> None:
    session = CheckSession(ctx)
    report = session.report
    directory = ctx.options.directory
    try:
        report.section("STRUCTURE")
        missing = [name for name in ("Makefile", "README.md", ".gitignore") if not (directory / name).is_file()]
        session.check("KO" if missing else "OK", "Required files", "Fichiers attendus",
                      "missing: " + ", ".join(missing) if missing else "Makefile, README.md, .gitignore",
                      "absents : " + ", ".join(missing) if missing else "Makefile, README.md, .gitignore")
        script = entry(directory)
        session.check("OK" if script else "KO", "Main script", "Script principal",
                      script or "not found (make -n run, main.py, fly_in.py)",
                      script or "introuvable (make -n run, main.py, fly_in.py)")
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
        check_readme(session, algorithm=True)
        readme = (directory / "README.md").read_text(errors="replace") if (directory / "README.md").is_file() else ""
        wanted = (("visual representation", r"visual|display|graphic|colou?r|pygame|terminal"),
                  ("example input / output", r"example|exemple"), ("AI usage", r"\bAI\b|\bIA\b|ChatGPT|Claude|LLM"))
        absent_parts = [label for label, pattern in wanted if not re.search(pattern, readme, re.I)]
        session.check("WARN" if absent_parts else "OK", "README (Fly-in)", "README (Fly-in)",
                      "missing: " + ", ".join(absent_parts) if absent_parts else "algorithm, visual, example, AI",
                      "manquant : " + ", ".join(absent_parts) if absent_parts else "algorithme, visuel, exemple, IA")

        report.section(session.text("STYLE & TYPING", "STYLE & TYPAGE"))
        files = _python_files(directory, ctx.options.ignore_hidden)
        check_flake8(session, files)
        if not ctx.options.norm or not shutil.which("mypy"):
            session.check("SKIP", "mypy", "mypy", "disabled or not installed", "désactivé ou non installé")
        elif files:
            import hashlib
            cache = str(session.directory / "mypy_cache" / hashlib.sha1(str(directory.resolve()).encode())
                        .hexdigest()[:12])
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
        trees: dict[str, ast.Module] = {}
        for rel in files:
            try:
                trees[rel] = ast.parse((directory / rel).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, SyntaxError):
                continue
        undocumented = [f"{rel}:{node.lineno} {node.name}" for rel, tree in trees.items() for node in ast.walk(tree)
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                        and ast.get_docstring(node) is None]
        session.check("KO" if undocumented else "OK", "Docstrings (PEP 257)", "Docstrings (PEP 257)",
                      f"{len(undocumented)} function(s) / class(es) without one" if undocumented
                      else "every function and class", f"{len(undocumented)} fonction(s) / classe(s) sans"
                      if undocumented else "chaque fonction et classe", soft=True)
        session.details(undocumented, 8)

        report.section("CODE")
        forbidden = []
        for rel, tree in trees.items():
            for node in ast.walk(tree):
                names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else \
                    [node.module or ""] if isinstance(node, ast.ImportFrom) and not node.level else []
                forbidden += [f"{rel}:{node.lineno} {name}" for name in names
                              if any(name == lib or name.startswith(lib + ".") for lib in FORBIDDEN)]
        session.check("KO" if forbidden else "OK", "Graph libraries", "Bibliothèques de graphes",
                      f"{len(forbidden)} forbidden import(s) (networkx, graphlib...)" if forbidden
                      else "none (networkx, graphlib... are forbidden)",
                      f"{len(forbidden)} import(s) interdit(s) (networkx, graphlib...)" if forbidden
                      else "aucune (networkx, graphlib... interdites)")
        session.details(forbidden, 6)
        loose = _module_functions(directory, files)
        session.check("WARN" if loose else "OK", "Object-oriented", "Orienté objet",
                      f"{len(loose)} function(s) outside a class" if loose else "every function in a class "
                      "(main() aside)", f"{len(loose)} fonction(s) hors d'une classe" if loose
                      else "toutes les fonctions dans une classe (main() à part)")
        session.details(loose, 6)
        with_calls = {id(item.context_expr) for tree in trees.values() for node in ast.walk(tree)
                      if isinstance(node, ast.With) for item in node.items}
        bare_open = [f"{rel}:{node.lineno}" for rel, tree in trees.items() for node in ast.walk(tree)
                     if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open"
                     and id(node) not in with_calls]
        session.check("WARN" if bare_open else "OK", "Context managers", "Context managers",
                      f"open() outside a with: {len(bare_open)}" if bare_open else "every open() in a with",
                      f"open() hors d'un with : {len(bare_open)}" if bare_open else "chaque open() dans un with")
        session.details(bare_open, 4)
        check_uncalled(session, trees)
    finally:
        report.write(ctx.checks_file)


@dataclass(frozen=True)
class FlyinProject(PythonProject):
    default_timeout: int = 30

    def matches(self, directory: Path, *, ignore_hidden: bool = False) -> bool:
        if (directory / "a_maze_ing.py").is_file():
            return False
        names = ("fly_in.py", "flyin.py", "fly-in.py")
        if any((directory / name).is_file() for name in names):
            return True
        # a map in the subject's format next to a Makefile
        if not (directory / "Makefile").is_file():
            return False
        for path in [*directory.glob("*.txt"), *directory.glob("map*/**/*.txt")][:40]:
            try:
                head = path.read_text(encoding="utf-8", errors="replace")[:400]
            except OSError:
                continue
            if re.search(r"^\s*nb_drones\s*:", head, re.M) and "start_hub" in head:
                return True
        return False

    def checks(self, ctx: Context) -> None:
        flyin_checks(ctx)

    def run(self, ctx: Context) -> int:
        for cache in (_ENTRY, _PY):
            cache.pop(ctx.options.directory, None)
        for key in [key for key in _RUNS if key[0] == str(ctx.options.directory)]:
            del _RUNS[key]
        return PythonProject.run(self, ctx)


def _label(rel: str) -> str:
    return Path(rel).stem.split("_", 1)[1].replace("_", " ")


SUITES: tuple[PySuite, ...] = (
    PySuite("subject", "maps of the subject", (), aliases=("maps", "benchmark"), cases=(
        *(PyTestCase(f"{rel.split('/')[0]}: {_label(rel)} (≤ {math.floor(opt * 1.25)})",
                     f"{rel.split('/')[0]} : {_label(rel)} (≤ {math.floor(opt * 1.25)})",
                     _subject_map(rel, opt)) for rel, opt in OPTIMA.items()),
        PyTestCase("optimum on the 9 maps (bonus)", "optimum sur les 9 cartes (bonus)", _optimum_everywhere,
                   speculative=True),
        PyTestCase("challenger: the impossible dream (optional)", "challenger : the impossible dream (facultatif)",
                   _subject_map(CHALLENGER[0], CHALLENGER[1], required=False), speculative=True, timeout=60),
    )),
    PySuite("rules", "movement rules", (), aliases=("own", "rules"), cases=tuple(
        PyTestCase(en, fr, _own_map(name, text, optimum, desc)) for en, fr, name, text, optimum, desc in OWN_MAPS)),
    PySuite("errors", "parsing errors", (), aliases=("error", "parser"), cases=(
        PyTestCase("no argument / missing file", "pas d'argument / fichier absent", _usage),
        *(PyTestCase(en, fr, _error_case(f"error_{index}", text, line))
          for index, (en, fr, text, line) in enumerate(ERRORS)),
        PyTestCase("messages name the line", "les messages donnent la ligne", _error_lines, speculative=True),
        *(PyTestCase(en, fr, _unsolvable(f"unsolvable_{index}", text))
          for index, (en, fr, text) in enumerate(UNSOLVABLE)),
    )),
)

PROJECT = FlyinProject(key="flyin", name="Fly-in", header="", subject="3.1",
                       aliases=("fly-in", "fly_in", "drones"),
                       specs=(ExerciseSpec("flyin", "", ()),), suites=SUITES)
