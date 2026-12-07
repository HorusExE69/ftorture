"""python-module-03 (Data Quest, v3.1): Python collections in a game.

ex0 sys.argv (lists), ex1 score stats with try/except, ex2 3D coordinates in
tuples read with input(), ex3 achievement sets (union / intersection /
difference), ex4 an inventory dict from argv, ex5 generators (gen_event,
consume_event), ex6 list and dict comprehensions.

Type hints are required everywhere (mypy --strict). Each exercise may use the
builtins it lists, str / int / float, and the data structures introduced so
far (list from ex0, tuple from ex2, set from ex3, dict from ex4) with all
their methods. The tests read the printed collections back with
ast.literal_eval, so they check the values and the logic; the exact wording
of the subject's examples is a ▲ ("Mimic the example").
"""
import ast
import json
import re
import sys
import textwrap
from pathlib import Path

from .python import PyOutcome, PySuite, PyTestCase, PythonProject, run_python_subprocess
from ..runtime import Context
from ..subject.python import BUILTIN_EXCEPTIONS, ExerciseSpec

# "handle exceptions gracefully": the built-in exceptions (and super() for an
# exception of your own) are usable everywhere
BASE = frozenset({"str", "int", "float", "super"}) | BUILTIN_EXCEPTIONS
LIST, TUPLE, SET, DICT = (frozenset({"list"}), frozenset({"list", "tuple"}), frozenset({"list", "tuple", "set"}),
                          frozenset({"list", "tuple", "set", "dict"}))


def _spec(key: str, file: str, builtins: set[str], structures: frozenset[str], imports: set[str],
          functions: tuple[str, ...] = ()) -> ExerciseSpec:
    return ExerciseSpec(key, key, (file,), authorized=frozenset(builtins) | structures | BASE,
                        allowed_imports=frozenset(imports), allow_classes=True, allow_main_block=True,
                        require_type_hints=True, expected_functions=functions)


SPECS: tuple[ExerciseSpec, ...] = (
    _spec("ex0", "ft_command_quest.py", {"len", "print"}, LIST, {"sys"}),
    _spec("ex1", "ft_score_analytics.py", {"len", "sum", "max", "min", "print"}, LIST, {"sys"}),
    _spec("ex2", "ft_coordinate_system.py", {"input", "round", "print"}, TUPLE, {"math"},
          ("get_player_pos",)),
    _spec("ex3", "ft_achievement_tracker.py", {"len", "print"}, SET, {"random"}, ("gen_player_achievements",)),
    _spec("ex4", "ft_inventory_system.py", {"len", "print", "sum", "list", "round"}, DICT, {"sys"}),
    _spec("ex5", "ft_data_stream.py", {"next", "range", "len", "print"}, DICT, {"typing", "random"},
          ("gen_event", "consume_event")),
    _spec("ex6", "ft_data_alchemist.py", {"print", "len", "sum", "round"}, DICT, {"random"}),
)


# ---- running the script ----------------------------------------------------
# input() after the last line given: raises an exception that `except
# Exception` does not catch, so a script that rejects a valid line stops with
# a clear message instead of looping on EOFError until the timeout
NO_MORE_INPUT = """
import io, runpy, sys
class NoMoreInput(BaseException):
    pass
class Lines(io.StringIO):
    def readline(self, *args):
        line = super().readline(*args)
        if not line:
            raise NoMoreInput('input() called again after the last line given')
        return line
sys.stdin = Lines(sys.stdin.read())
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def _run(ctx: Context, directory: Path, rel: str, args: tuple[str, ...] = (), stdin: str | None = None,
         timeout: int = 5) -> tuple[int, str, str]:
    """python3 <file> [args] from the exercise folder, as in the subject (so
    sys.argv[0] is the bare file name). With stdin: input() past its last
    line raises NoMoreInput."""
    path = directory / rel
    wrapper = ["-c", NO_MORE_INPUT] if stdin else []
    return run_python_subprocess(ctx, [sys.executable, *wrapper, path.name, *args], cwd=path.parent,
                                 stdin=stdin, timeout=timeout)


def _shown(rel: str, args: tuple[str, ...], stdin: str | None = None) -> str:
    quoted = " ".join(repr(a) if (" " in a or not a) else a for a in args)
    text = f"python3 {Path(rel).name} {quoted}".strip()
    return text + (f" <<< {stdin!r}" if stdin else "")


def _crashed(status: int, stdout: str, stderr: str, shown: str, timeout: int) -> PyOutcome | None:
    if status == 124:
        return PyOutcome(False, f"timeout ({timeout}s)", input_desc=shown, timed_out=True)
    if "NoMoreInput" in stderr:
        return PyOutcome(False, "still asks for input after the last line: a valid line was rejected",
                         input_desc=shown, actual=stdout.strip()[-400:])
    if status != 0 or stderr.strip():
        err = (stderr.strip().splitlines() or [f"exit {status}"])[-1]
        return PyOutcome(False, f"the program crashed: {err}", input_desc=shown, actual=stderr.strip()[-400:])
    return None


def _script(rel: str, check, args: tuple[str, ...] = (), stdin: str | None = None, runs: int = 1):
    """Run the script and hand its output to check(stdout) -> list of problems
    (empty: OK); several runs for the random exercises."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        shown = _shown(rel, args, stdin)
        for _ in range(runs):
            status, stdout, stderr = _run(ctx, directory, rel, args, stdin, timeout)
            crash = _crashed(status, stdout, stderr, shown, timeout)
            if crash:
                return crash
            problems = check(stdout)
            if problems:
                return PyOutcome(False, "; ".join(problems[:3]), input_desc=shown, actual=stdout.strip()[-500:])
        return PyOutcome(True)
    return runner


def _exact(rel: str, expected: str, args: tuple[str, ...] = (), stdin: str | None = None):
    """The subject's example, line for line (a ▲: "mimic the example")."""
    def check(stdout: str) -> list[str]:
        got = [line.rstrip() for line in stdout.strip().splitlines()]
        want = expected.strip().splitlines()
        if got == want:
            return []
        line = next((i for i, (g, w) in enumerate(zip(got, want)) if g != w), min(len(got), len(want)))
        return [f"line {line + 1}: {got[line] if line < len(got) else '(nothing)'!r}, "
                f"subject: {want[line] if line < len(want) else '(nothing)'!r}"]
    return _script(rel, check, args, stdin)


def _value(stdout: str, label: str) -> object:
    """The Python literal printed after `label` on its line (None if absent or
    not a literal)."""
    match = re.search(re.escape(label) + r"\s*:?\s*(.+)$", stdout, re.I | re.M)
    if not match:
        return None
    text = match.group(1).strip()
    if text == "set()":
        return set()
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return None


def _number(stdout: str, label: str) -> float | None:
    """The number after the regex `label` on its line."""
    match = re.search(label + r"[^\n\d-]*(-?\d+(?:\.\d+)?)", stdout, re.I)
    return float(match.group(1)) if match else None


# ---- function tests inside the student's module ----------------------------
def _module(rel: str, code: str, desc: str, *, feed: str = "1,2,3\n4,5,6\n" * 4, argv: tuple[str, ...] = (),
            package: str = ""):
    """Import the file (its output hidden, stdin fed with valid input, so a
    script without a main guard still loads), then run `code`, which prints
    a JSON {ok, detail, actual} on its last line. With `package`: import that
    package from the folder of `rel` instead (relative imports work)."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        path = directory / rel
        load = (f"sys.path.insert(0, {str(path.parent)!r})\nmod = importlib.import_module({package!r})"
                if package else "_spec.loader.exec_module(mod)")
        harness = f"""
import importlib.util, inspect, io, json, sys, contextlib
sys.argv = [{path.name!r}, *{list(argv)!r}]
sys.stdin = io.StringIO({feed!r})
_spec = importlib.util.spec_from_file_location('_student_mod', {str(path)!r})
mod = importlib.util.module_from_spec(_spec)
def done(problems, **extra):
    print(json.dumps({{'ok': not problems, 'detail': '; '.join(problems[:3]), **extra}}, default=repr))
    raise SystemExit(0)
try:
    with contextlib.redirect_stdout(io.StringIO()):
{textwrap.indent(load, "        ")}
except BaseException as exc:
    done([f'importing the file failed: {{type(exc).__name__}}: {{exc}}'])
def get(name):
    fn = getattr(mod, name, None)
    if not callable(fn):
        done([f'missing {{name}}()'])
    return fn
def required(fn):
    return [p for p in inspect.signature(fn).parameters.values() if p.default is inspect.Parameter.empty
            and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
class NoMoreInput(BaseException):
    pass
class Lines(io.StringIO):
    def readline(self, *args):
        line = super().readline(*args)
        if not line:
            raise NoMoreInput('input() called again after the last line given')
        return line
def quiet(fn, *args, stdin=None):
    if stdin is not None:
        sys.stdin = Lines(stdin)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            return 'ok', fn(*args), out.getvalue()
    except BaseException as exc:
        return type(exc).__name__, str(exc), out.getvalue()
"""
        status, stdout, stderr = run_python_subprocess(ctx, [sys.executable, "-c", harness + code],
                                                       cwd=path.parent, timeout=timeout)
        if status == 124:
            return PyOutcome(False, f"timeout ({timeout}s)", input_desc=desc, timed_out=True)
        lines = [line for line in stdout.splitlines() if line.strip()]
        try:
            payload = json.loads(lines[-1])
        except (IndexError, ValueError):
            err = (stderr.strip() or stdout.strip()).splitlines()
            return PyOutcome(False, err[-1] if err else f"exit {status}", input_desc=desc,
                             actual="\n".join(err[-4:]))
        return PyOutcome(bool(payload.get("ok")), str(payload.get("detail", "")), input_desc=desc,
                         actual=str(payload.get("actual", ""))[:400])
    return runner


def _ast(rel: str, check):
    """check(tree) -> problem or ''."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        try:
            tree = ast.parse((directory / rel).read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError) as exc:
            return PyOutcome(False, str(exc))
        problem = check(tree)
        return PyOutcome(not problem, problem)
    return runner


# ---- ex0 · ft_command_quest ------------------------------------------------
def _arguments(args: tuple[str, ...]):
    def check(stdout: str) -> list[str]:
        problems = []
        if not re.search(r"^Program name:\s*ft_command_quest\.py\s*$", stdout, re.M | re.I):
            problems.append("'Program name: ft_command_quest.py' not printed")
        for index, arg in enumerate(args, 1):
            if not re.search(rf"^Argument {index}:\s?{re.escape(arg)}\s*$", stdout, re.M | re.I):
                problems.append(f"'Argument {index}: {arg}' not printed")
        if args and re.search(r"^Argument 0", stdout, re.M | re.I):
            problems.append("the program name is printed again as an argument")
        if not args and "no argument" not in stdout.lower():
            problems.append("'No arguments provided!' not printed")
        if args and not re.search(rf"\b{len(args)}\s*$", _line(stdout, "received") or _line(stdout, "provided"),
                                  re.M):
            problems.append(f"the number of arguments ({len(args)}) is not printed")
        if not re.search(rf"^Total arguments:\s*{len(args) + 1}\s*$", stdout, re.M | re.I):
            problems.append(f"'Total arguments: {len(args) + 1}' not printed")
        return problems
    return check


def _line(stdout: str, word: str) -> str:
    return next((line for line in stdout.splitlines() if word in line.lower()), "")


# ---- ex1 · ft_score_analytics ----------------------------------------------
def _stats(args: tuple[str, ...], valid: list[int], invalid: tuple[str, ...] = ()):
    def check(stdout: str) -> list[str]:
        problems = []
        for bad in invalid:
            if bad.strip("'") not in stdout:
                problems.append(f"no error message for {bad!r}")
        if not valid:
            if "no score" not in stdout.lower():
                problems.append("no 'No scores provided. Usage: ...' message")
            if re.search(r"total score|average", stdout, re.I):
                problems.append("stats printed with no valid score")
            return problems
        # the labels' wording is the ▲ test; here the values
        processed = _value(stdout, "Scores processed")
        if processed is not None and processed != valid:
            problems.append(f"'Scores processed' shows {processed!r}, expected {valid}")
        average = sum(valid) / len(valid)
        for label, pattern, want in (
                ("Total players", r"(?:total|number of) players?", len(valid)),
                ("Total score", r"total score", sum(valid)), ("Average score", r"average(?: score)?", average),
                ("High score", r"(?:high|highest|max|best)(?:imum)? score", max(valid)),
                ("Low score", r"(?:low|lowest|min|worst)(?:imum)? score", min(valid)),
                ("Score range", r"(?:score )?range", max(valid) - min(valid))):
            got = _number(stdout, pattern)
            if got is None or abs(got - want) > 0.05:
                problems.append(f"{label}: {got}, expected {round(want, 1) if label == 'Average score' else want}")
        return problems
    return check


EX1_EXAMPLE = """=== Player Score Analytics ===
Scores processed: [1500, 2300, 1800, 2100, 1950]
Total players: 5
Total score: 9650
Average score: 1930.0
High score: 2300
Low score: 1500
Score range: 800"""


# ---- ex2 · ft_coordinate_system --------------------------------------------
def _coordinates(first: tuple[float, float, float], center: str, between: str):
    def check(stdout: str) -> list[str]:
        problems = []
        tuple_text = repr(first)
        if tuple_text not in stdout:
            problems.append(f"the first tuple {tuple_text} is not printed")
        x, y, z = first
        if not re.search(rf"X\s*=\s*{re.escape(repr(x))}\b.*Y\s*=\s*{re.escape(repr(y))}\b.*"
                         rf"Z\s*=\s*{re.escape(repr(z))}\b", stdout, re.I):
            problems.append(f"'It includes: X={x}, Y={y}, Z={z}' not printed")
        for label, want in (("center", center), ("between", between)):
            line = _line(stdout, label)
            if want not in line:
                problems.append(f"distance {label}: expected {want}, got {line.strip()!r}")
        return problems
    return check


def _player_pos(rel: str):
    code = """
fn = get('get_player_pos')
if required(fn):
    done([f'get_player_pos() takes parameters: {[p.name for p in required(fn)]}'])
problems = []
for feed, want in (('1,2,3\\n', (1.0, 2.0, 3.0)), ('hello\\n1,2\\n1,2,3,4\\n,,\\n-1.5, 2 ,1e2\\n', (-1.5, 2.0, 100.0)),
                   ('4,abc,5\\n4,5,6\\n', (4.0, 5.0, 6.0)), (' 0.5 , 0.25 , 7 \\n', (0.5, 0.25, 7.0))):
    state, value, out = quiet(fn, stdin=feed)
    if state == 'NoMoreInput':
        problems.append(f'input {feed!r}: still asks after the last line (a valid line was rejected)')
    elif state != 'ok':
        problems.append(f'input {feed!r}: {state}: {value}')
    elif type(value) is not tuple:
        problems.append(f'input {feed!r}: returned a {type(value).__name__}, not a tuple')
    elif value != want or any(type(v) is not float for v in value):
        problems.append(f'input {feed!r}: returned {value!r}, expected {want!r} (floats)')
done(problems)
"""
    return _module(rel, code, "get_player_pos() <<< '1,2,3' / 'hello' then '-1.5, 2 ,1e2' / '4,abc,5'...")


def _eof(rel: str):
    """Ctrl-D at the prompt: input() raises EOFError ("handle exceptions
    gracefully to avoid crashes")."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        status, stdout, stderr = _run(ctx, directory, rel, (), "", timeout)
        if status == 124:
            return PyOutcome(False, "loops forever on end of input (Ctrl-D)", input_desc="Ctrl-D", timed_out=True)
        if "Traceback" in stderr:
            return PyOutcome(False, "crashes on end of input (Ctrl-D): "
                             + (stderr.strip().splitlines() or [""])[-1], input_desc="Ctrl-D")
        return PyOutcome(True)
    return runner


EX2_STDIN = "hello world\n1.0 , 2.5, 3.0\n4,abc,5\n4,5,6\n"
EX2_EXAMPLE = """=== Game Coordinate System ===

Get a first set of coordinates
Enter new coordinates as floats in format 'x,y,z': Invalid syntax
Enter new coordinates as floats in format 'x,y,z': Got a first tuple: (1.0, 2.5, 3.0)
It includes: X=1.0, Y=2.5, Z=3.0
Distance to center: 4.0311

Get a second set of coordinates
Enter new coordinates as floats in format 'x,y,z': Error on parameter 'abc': could not convert string to float: 'abc'
Enter new coordinates as floats in format 'x,y,z': Distance between the 2 sets of coordinates: 4.9244"""


# ---- ex3 · ft_achievement_tracker ------------------------------------------
def _achievement_sets(stdout: str) -> list[str]:
    players: dict[str, set] = {}
    only: dict[str, set] = {}
    missing: dict[str, set] = {}
    union = common = None
    for line in stdout.splitlines():
        match = re.match(r"\s*(.*?)\s*:\s*(\{.*\}|set\(\))\s*$", line)
        if not match:
            continue
        label, text = match.groups()
        try:
            value = set() if text == "set()" else ast.literal_eval(text)
        except (ValueError, SyntaxError):
            continue
        if not isinstance(value, set):
            continue
        lower = label.lower()
        if lower.startswith("player "):
            players[label[7:].strip()] = value
        elif lower.startswith("only ") and lower.endswith(" has"):
            only[label[5:-4].strip()] = value
        elif lower.endswith(" is missing"):
            missing[label[:-11].strip()] = value
        elif "distinct" in lower or "unique" in lower:
            union = value
        elif "common" in lower:
            common = value
    if len(players) < 4:
        return [f"{len(players)} 'Player NAME: {{...}}' set(s) printed, at least 4 needed"]
    problems = []
    every = set().union(*players.values())
    shared = set.intersection(*players.values())
    if union != every:
        problems.append("'All distinct achievements' is not the union of the players' sets")
    if common != shared:
        problems.append("'Common achievements' is not the intersection of the players' sets")
    for name, owned in players.items():
        others = set().union(*(s for n, s in players.items() if n != name))
        if name not in only:
            problems.append(f"no 'Only {name} has:' set")
        elif only[name] != owned - others:
            problems.append(f"'Only {name} has' is not {name}'s set minus everyone else's")
        if name not in missing:
            problems.append(f"no '{name} is missing:' set")
        elif missing[name] & owned or not every - owned <= missing[name]:
            problems.append(f"'{name} is missing' must be every achievement {name} does not have")
    full = [missing[n] | players[n] for n in players if n in missing]
    if full and any(f != full[0] for f in full):
        problems.append("'is missing' + the player's set is not the same full list for every player")
    return problems


def _gen_achievements(rel: str):
    code = """
fn = get('gen_player_achievements')
pool = [f'Achievement {i}' for i in range(20)]
args = () if not required(fn) else (pool,) if len(required(fn)) == 1 else None
if args is None:
    done([f'gen_player_achievements() takes {len(required(fn))} parameters'])
problems, sizes = [], set()
for _ in range(40):
    state, value, _ = quiet(fn, *args)
    if state != 'ok':
        done([f'gen_player_achievements() raised {state}: {value}'])
    if not isinstance(value, set):
        done([f'gen_player_achievements() returned a {type(value).__name__}, not a set'], actual=repr(value)[:200])
    if args and not value <= set(pool):
        done(['the set has achievements that are not in the list given'], actual=repr(value)[:200])
    sizes.add(len(value))
if len(sizes) < 2:
    problems.append(f'always {sizes.pop()} achievements: the number must be random')
done(problems)
"""
    return _module(rel, code, "gen_player_achievements() x40")


# ---- ex4 · ft_inventory_system ---------------------------------------------
EX4_ARGS = ("sword:1", "potion:5", "shield:2", "armor:3", "helmet:1", "sword:2", "hello", "key:value")
EX4_EXAMPLE = """=== Inventory System Analysis ===
Redundant item 'sword' - discarding
Error - invalid parameter 'hello'
Quantity error for 'key': invalid literal for int() with base 10: 'value'
Got inventory: {'sword': 1, 'potion': 5, 'shield': 2, 'armor': 3, 'helmet': 1}
Item list: ['sword', 'potion', 'shield', 'armor', 'helmet']
Total quantity of the 5 items: 12
Item sword represents 8.3%
Item potion represents 41.7%
Item shield represents 16.7%
Item armor represents 25.0%
Item helmet represents 8.3%
Item most abundant: potion with quantity 5
Item least abundant: sword with quantity 1
Updated inventory: {'sword': 1, 'potion': 5, 'shield': 2, 'armor': 3, 'helmet': 1, 'magic_item': 1}"""


def _inventory(want: dict[str, int], errors: tuple[str, ...] = ()):
    def check(stdout: str) -> list[str]:
        problems = [f"no error message for {e!r}" for e in errors if f"'{e}'" not in stdout and e not in stdout]
        got = _value(stdout, "Got inventory")
        if got != want or (isinstance(got, dict) and list(got) != list(want)):
            return problems + [f"'Got inventory: {want}' not printed (got {got!r})"]
        if _value(stdout, "Item list") != list(want):
            problems.append(f"'Item list: {list(want)}' not printed")
        total = sum(want.values())
        line = _line(stdout, "total")
        if not re.search(rf"\b{len(want)} items?\b", line) or not re.search(rf"\b{total}\s*$", line):
            problems.append(f"'Total quantity of the {len(want)} items: {total}' not printed (got {line.strip()!r})")
        for item, quantity in want.items():
            percent = f"{quantity / total * 100:.1f}%"
            if not re.search(rf"\b{re.escape(item)}\b.*\b{re.escape(percent)}", stdout):
                problems.append(f"'Item {item} represents {percent}' not printed")
        most = max(want, key=lambda k: want[k])        # first one on a tie
        least = min(want, key=lambda k: want[k])
        for word, item in (("most", most), ("least", least)):
            line = _line(stdout, word)
            if not re.search(rf"\b{re.escape(item)}\b.*\b{want[item]}\s*$", line):
                problems.append(f"{word} abundant: expected {item} with quantity {want[item]}, got {line.strip()!r}")
        updated = _value(stdout, "Updated inventory")
        if not (isinstance(updated, dict) and len(updated) == len(want) + 1
                and all(updated.get(k) == v for k, v in want.items())):
            problems.append(f"'Updated inventory' must be the inventory plus one new item (got {updated!r})")
        return problems
    return check


def _no_crash(rel: str, args: tuple[str, ...]):
    return _script(rel, lambda stdout: [], args)


# ---- ex5 · ft_data_stream --------------------------------------------------
def _stream(stdout: str) -> list[str]:
    events = re.findall(r"^Event (\d+): Player (.+?) did action (.+?)\s*$", stdout, re.M)
    if len(events) != 1000 or [int(e[0]) for e in events] != list(range(1000)):
        return [f"{len(events)} 'Event N: Player NAME did action ACTION' lines, expected Event 0 to Event 999"]
    built = _value(stdout, "Built list of 10 events")
    if not (isinstance(built, list) and len(built) == 10
            and all(isinstance(e, tuple) and len(e) == 2 for e in built)):
        return [f"'Built list of 10 events: [...]' must show a list of 10 (name, action) tuples (got {built!r})"]
    remaining = list(built)
    got_lines = re.findall(r"^Got event from list:\s*(.+?)\s*$", stdout, re.M)
    left_lines = re.findall(r"^Remains in list:\s*(.+?)\s*$", stdout, re.M)
    if len(got_lines) != 10 or len(left_lines) != 10:
        return [f"{len(got_lines)} 'Got event from list' / {len(left_lines)} 'Remains in list' lines, expected 10"]
    for got_text, left_text in zip(got_lines, left_lines):
        try:
            got, left = ast.literal_eval(got_text), ast.literal_eval(left_text)
        except (ValueError, SyntaxError):
            return [f"cannot read {got_text!r} / {left_text!r}"]
        if got not in remaining:
            return [f"got {got!r}, which is not in the list"]
        remaining.remove(got)
        if sorted(left) != sorted(remaining):
            return [f"after taking {got!r} the list should be {remaining!r}, got {left!r}"]
    return []


def _generators(rel: str):
    code = """
problems = []
gen_event, consume = get('gen_event'), get('consume_event')
for name, fn in (('gen_event', gen_event), ('consume_event', consume)):
    if not inspect.isgeneratorfunction(fn):
        problems.append(f'{name}() is not a generator function (no yield)')
if problems:
    done(problems)
args = () if not required(gen_event) else (['alice', 'bob', 'charlie', 'dylan'], ['run', 'eat', 'sleep'])[
    :len(required(gen_event))]
stream = gen_event(*args)
seen = set()
for _ in range(2000):
    try:
        event = next(stream)
    except BaseException as exc:
        done([f'next() on gen_event() raised {type(exc).__name__}: it must be endless'])
    if not (isinstance(event, tuple) and len(event) == 2 and all(isinstance(v, str) for v in event)):
        done([f'gen_event() yielded {event!r}, not a (name, action) tuple of str'])
    seen.add(event)
if len(seen) < 2:
    problems.append('gen_event() always yields the same event: it must be random')
events = [('alice', 'run'), ('bob', 'eat'), ('alice', 'run'), ('dylan', 'swim'), ('bob', 'grab')]
work = list(events)
state, value, _ = quiet(lambda: list(consume(work)))
if state != 'ok':
    problems.append(f'consume_event(list) raised {state}: {value}')
elif sorted(value) != sorted(events):
    problems.append(f'consume_event() yielded {value!r}, expected each event once')
elif work:
    problems.append(f'consume_event() must remove each event from the list (left: {work!r})')
done(problems)
"""
    return _module(rel, code, "gen_event() x2000, consume_event([5 events])")


def _for_consume(tree: ast.Module) -> str:
    used = any(isinstance(node, ast.For) and isinstance(node.iter, ast.Call)
               and getattr(node.iter.func, "id", getattr(node.iter.func, "attr", "")) == "consume_event"
               for node in ast.walk(tree))
    return "" if used else "consume_event() must be used directly in a for .. in consume_event(...) loop"


# ---- ex6 · ft_data_alchemist -----------------------------------------------
def _alchemy(stdout: str) -> list[str]:
    initial = _value(stdout, "Initial list of players")
    if not (isinstance(initial, list) and initial and all(isinstance(n, str) for n in initial)):
        return [f"'Initial list of players: [...]' not printed (got {initial!r})"]
    problems = []
    capitalized = [name.capitalize() for name in initial]
    if not any(n == c for n, c in zip(initial, capitalized)) or all(n == c for n, c in zip(initial, capitalized)):
        problems.append("the initial list must mix capitalized and non-capitalized names")
    if _value(stdout, "all names capitalized") != capitalized:
        problems.append(f"'New list with all names capitalized: {capitalized}' not printed")
    only = _value(stdout, "capitalized names only")
    strict = [n for n in initial if n == n.capitalize()]
    first_upper = [n for n in initial if n[:1].isupper()]
    if only not in (strict, first_upper):
        problems.append(f"'New list of capitalized names only: {strict}' not printed (got {only!r})")
    scores = _value(stdout, "Score dict")
    if not (isinstance(scores, dict) and list(scores) == list(dict.fromkeys(capitalized))
            and all(isinstance(v, int) for v in scores.values())):
        return problems + [f"'Score dict' must map every capitalized name to an int score (got {scores!r})"]
    average = sum(scores.values()) / len(scores)
    got = _number(stdout, "average is")
    if got is None or abs(got - average) > 0.006:
        problems.append(f"Score average: {got}, expected {round(average, 2)}")
    high = {k: v for k, v in scores.items() if v > average}
    if _value(stdout, "High scores") != high:
        problems.append(f"'High scores: {high}' not printed (the scores above the average)")
    return problems


def _comprehensions(tree: ast.Module) -> str:
    lists = sum(isinstance(n, ast.ListComp) for n in ast.walk(tree))
    dicts = sum(isinstance(n, ast.DictComp) for n in ast.walk(tree))
    missing = []
    if lists < 2:
        missing.append(f"{lists} list comprehension(s), 2 needed")
    if dicts < 2:
        missing.append(f"{dicts} dict comprehension(s), 2 needed")
    return "; ".join(missing)


# ---- suites ----------------------------------------------------------------
T0, T1, T2 = "ex0/ft_command_quest.py", "ex1/ft_score_analytics.py", "ex2/ft_coordinate_system.py"
T3, T4, T5 = "ex3/ft_achievement_tracker.py", "ex4/ft_inventory_system.py", "ex5/ft_data_stream.py"
T6 = "ex6/ft_data_alchemist.py"
WORDING = ("same text as the subject", "même texte que le sujet")

SUITES: tuple[PySuite, ...] = (
    PySuite("ex0", "ex0 · ft_command_quest", (T0,), aliases=("0", "command"), cases=(
        PyTestCase("no argument", "aucun argument", _script(T0, _arguments(()))),
        PyTestCase("hello world 42", "hello world 42",
                   _script(T0, _arguments(("hello", "world", "42")), ("hello", "world", "42"))),
        PyTestCase("one argument with spaces", "un argument avec espaces",
                   _script(T0, _arguments(("Data Quest",)), ("Data Quest",))),
        PyTestCase("odd arguments", "arguments bizarres",
                   _script(T0, _arguments(("", "-n", "*", "é")), ("", "-n", "*", "é"))),
        PyTestCase(*WORDING, _exact(T0, "=== Command Quest ===\nProgram name: ft_command_quest.py\n"
                                        "Arguments received: 3\nArgument 1: hello\nArgument 2: world\n"
                                        "Argument 3: 42\nTotal arguments: 4", ("hello", "world", "42")),
                   speculative=True),
    )),
    PySuite("ex1", "ex1 · ft_score_analytics", (T1,), aliases=("1", "score"), cases=(
        PyTestCase("subject scores", "scores du sujet",
                   _script(T1, _stats(("1500", "2300", "1800", "2100", "1950"), [1500, 2300, 1800, 2100, 1950]),
                           ("1500", "2300", "1800", "2100", "1950"))),
        PyTestCase("no argument", "aucun argument", _script(T1, _stats((), []))),
        PyTestCase("only invalid", "que des invalides",
                   _script(T1, _stats(("ab", "ac"), [], ("'ab'", "'ac'")), ("ab", "ac"))),
        PyTestCase("invalid ones discarded", "invalides écartés",
                   _script(T1, _stats(("100", "abc", "200", "4x"), [100, 200], ("'abc'", "'4x'")),
                           ("100", "abc", "200", "4x"))),
        PyTestCase("a single score", "un seul score", _script(T1, _stats(("42",), [42]), ("42",))),
        PyTestCase(*WORDING, _exact(T1, EX1_EXAMPLE, ("1500", "2300", "1800", "2100", "1950")), speculative=True),
    )),
    PySuite("ex2", "ex2 · ft_coordinate_system", (T2,), aliases=("2", "coordinate"), cases=(
        PyTestCase("get_player_pos() retries, tuple", "get_player_pos() réessaie, tuple", _player_pos(T2)),
        PyTestCase("subject session", "session du sujet",
                   _script(T2, _coordinates((1.0, 2.5, 3.0), "4.0311", "4.9244"), stdin=EX2_STDIN)),
        PyTestCase("negatives, exponent, spaces", "négatifs, exposant, espaces",
                   _script(T2, _coordinates((3.0, 4.0, 0.0), "5.0", "10.0"),
                           stdin="3, 4 ,0\n,,\n1,2\n-3,-4,0\n")),
        PyTestCase("end of input (Ctrl-D)", "fin d'entrée (Ctrl-D)", _eof(T2), speculative=True),
        PyTestCase(*WORDING, _exact(T2, EX2_EXAMPLE, stdin=EX2_STDIN), speculative=True),
    )),
    PySuite("ex3", "ex3 · ft_achievement_tracker", (T3,), aliases=("3", "achievement"), cases=(
        PyTestCase("gen_player_achievements(): a set", "gen_player_achievements() : un set",
                   _gen_achievements(T3)),
        PyTestCase("union / intersection / difference", "union / intersection / différence",
                   _script(T3, _achievement_sets, runs=5)),
    )),
    PySuite("ex4", "ex4 · ft_inventory_system", (T4,), aliases=("4", "inventory"), cases=(
        PyTestCase("subject inventory", "inventaire du sujet",
                   _script(T4, _inventory({"sword": 1, "potion": 5, "shield": 2, "armor": 3, "helmet": 1},
                                          ("sword", "hello", "key")), EX4_ARGS)),
        PyTestCase("4 items, ties", "4 objets, égalités",
                   _script(T4, _inventory({"axe": 2, "bow": 2, "gem": 1, "orb": 1}),
                           ("axe:2", "bow:2", "gem:1", "orb:1"))),
        PyTestCase("empty inventory", "inventaire vide", _no_crash(T4, ())),
        PyTestCase("only zero quantities", "quantités nulles", _no_crash(T4, ("a:0", "b:0"))),
        PyTestCase("odd parameters", "paramètres bizarres", _no_crash(T4, ("a:", ":5", "a:b:c", "x:-3", "y:1"))),
        PyTestCase(*WORDING, _exact(T4, EX4_EXAMPLE, EX4_ARGS), speculative=True),
    )),
    PySuite("ex5", "ex5 · ft_data_stream", (T5,), aliases=("5", "stream"), cases=(
        PyTestCase("gen_event / consume_event", "gen_event / consume_event", _generators(T5)),
        PyTestCase("for .. in consume_event()", "for .. in consume_event()", _ast(T5, _for_consume)),
        PyTestCase("1000 events, then the list", "1000 événements, puis la liste", _script(T5, _stream, runs=3)),
    )),
    PySuite("ex6", "ex6 · ft_data_alchemist", (T6,), aliases=("6", "alchemist"), cases=(
        PyTestCase("2 list + 2 dict comprehensions", "2 list + 2 dict comprehensions", _ast(T6, _comprehensions)),
        PyTestCase("names, scores, average", "noms, scores, moyenne", _script(T6, _alchemy, runs=3)),
    )),
)

PROJECT = PythonProject(
    key="py03",
    name="python-module-03",
    header="",
    subject="3.1",
    aliases=("python03", "python-module-03", "data_quest"),
    specs=SPECS,
    suites=SUITES,
    check_naming_conventions=True,
)
