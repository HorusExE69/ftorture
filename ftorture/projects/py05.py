"""python-module-05 / python-module-06b (Code Nexus): abstract classes and patterns.

python-module-06b is the v1.0 subject (below); python-module-05 the v3.1 one
(ex0-ex2 only, in ex0/ ex1/ ex2/ folders). Auto-detection picks the key from
the layout; both keys run either layout.

ex0 data_processor.py (DataProcessor ABC, Numeric / Text / Log processors),
ex1 data_stream.py (DataStream routes a mixed stream by polymorphism), ex2
data_pipeline.py (ExportPlugin Protocol, CSV and JSON plugins), ex3 the ex3/
package (abstract factory + a transform capability that is not a Creature)
tested by battle.py and capacitor.py, ex4 the ex4/ package (abstract
strategy) tested by tournament.py.

The subject puts ex0-ex2 at the root of the repository. The older version
of the subject (v3.1) had ex0/ ex1/ ex2/ folders, only those three exercises
and every builtin: in that layout ex3 and ex4 are tested only when they are
there, and eval() / exec() are allowed. Only abc and typing may be imported
(plus your own ex3 / ex4 packages); every builtin but eval() and exec().
The deliberate ingest() of invalid data gives a mypy [arg-type] error the
subject asks to keep: it is accepted in ex0-ex2. The tests use your classes
directly; the exact wording of the examples is not checked.
"""
from dataclasses import dataclass, replace
from pathlib import Path

from .py03 import _module, _script
from .python import PyOutcome, PySuite, PyTestCase, PythonProject
from ..runtime import Context
from ..subject.python import BUILTIN_NAMES, ExerciseSpec

ALL_BUILTINS = BUILTIN_NAMES - {"eval", "exec"}
IMPORTS = frozenset({"abc", "typing"})


def _specs(prefix: dict[str, str]) -> tuple[ExerciseSpec, ...]:
    def spec(key: str, files: tuple[str, ...], packages: tuple[str, ...] = (), *, local: bool = False,
             expected: frozenset[str] = frozenset()) -> ExerciseSpec:
        return ExerciseSpec(key, prefix.get(key, ""), files, authorized=ALL_BUILTINS, allowed_imports=IMPORTS,
                            allow_classes=True, allow_main_block=True, require_type_hints=True,
                            packages=packages, allow_local_imports=local, mypy_expected=expected)
    return (
        spec("ex0", ("data_processor.py",), expected=frozenset({"arg-type"})),
        spec("ex1", ("data_stream.py",), expected=frozenset({"arg-type"})),
        spec("ex2", ("data_pipeline.py",), expected=frozenset({"arg-type"})),
        spec("ex3", ("ex3/__init__.py", "battle.py", "capacitor.py"), ("ex3",), local=True),
        spec("ex4", ("ex4/__init__.py", "tournament.py"), ("ex4",), local=True),
    )


BATCH = ("['Hello world', [3.14, -1, 2.71], [{'log_level': 'WARNING', 'log_message': 'Telnet access! Use ssh "
         "instead'}, {'log_level': 'INFO', 'log_message': 'User wil is connected'}], 42, ['Hi', 'five']]")

# ---- ex0 · the processors --------------------------------------------------
HIERARCHY = """
import abc
problems = []
DP = getattr(mod, 'DataProcessor', None)
if not inspect.isclass(DP):
    done(['missing class DataProcessor'])
if not issubclass(DP, abc.ABC):
    problems.append('DataProcessor must inherit from ABC')
abstract = getattr(DP, '__abstractmethods__', frozenset())
for name in ('validate', 'ingest'):
    if name not in abstract:
        problems.append(f'{name}() must be an abstract method of DataProcessor')
if 'output' in abstract or not callable(getattr(DP, 'output', None)):
    problems.append('output() must be a standard (not abstract) method of DataProcessor')
for name in ('NumericProcessor', 'TextProcessor', 'LogProcessor'):
    cls = getattr(mod, name, None)
    if not inspect.isclass(cls) or not issubclass(cls, DP):
        problems.append(f'{name} must inherit from DataProcessor')
        continue
    state, value, _ = quiet(cls)
    if state != 'ok':
        problems.append(f'{name}() raised {state}: {value}')
done(problems)
"""

PROCESSORS = """
def make(name):
    cls = getattr(mod, name, None)
    if not inspect.isclass(cls):
        done([f'missing class {name}'])
    state, value, _ = quiet(cls)
    if state != 'ok':
        done([f'{name}() raised {state}: {value}'])
    return value
LOGS = [{'log_level': 'NOTICE', 'log_message': 'Connection to server'},
        {'log_level': 'ERROR', 'log_message': 'Unauthorized access!!'}]
"""

VALIDATE = PROCESSORS + """
problems = []
cases = {
    'NumericProcessor': ([42, 3.14, -1, 0, [1, 2, 3], [1, 2.5, -3]],
                         ['Hello', '42', None, [1, 'a'], {'a': 'b'}, ['1']]),
    'TextProcessor': (['Hello', '', ['Hi', 'five']], [42, None, ['a', 1], {'a': 'b'}, 3.14]),
    'LogProcessor': ([LOGS[0], LOGS], ['Hello', 42, {'a': 1}, [LOGS[0], 3], ['x']]),
}
for name, (good, bad) in cases.items():
    proc = make(name)
    for data, want in [(d, True) for d in good] + [(d, False) for d in bad]:
        state, value, _ = quiet(proc.validate, data)
        if state != 'ok':
            problems.append(f'{name}.validate({data!r}) raised {state}: {value}')
        elif value is not want:
            problems.append(f'{name}.validate({data!r}) returned {value!r}, expected {want}')
done(problems)
"""

INGEST_INVALID = PROCESSORS + """
problems = []
for name, data in (('NumericProcessor', 'foo'), ('NumericProcessor', [1, 'x']), ('TextProcessor', 42),
                   ('TextProcessor', ['a', 2]), ('LogProcessor', 'Hello'), ('LogProcessor', {'a': 1})):
    proc = make(name)
    state, value, _ = quiet(proc.ingest, data)
    if state == 'ok':
        problems.append(f'{name}.ingest({data!r}) without validation did not raise an exception')
done(problems)
"""

OUTPUT = PROCESSORS + """
problems = []
def drain(proc, count, name):
    got = []
    for _ in range(count):
        state, value, _ = quiet(proc.output)
        if state != 'ok':
            problems.append(f'{name}.output() raised {state}: {value}')
            return got
        if not (type(value) is tuple and len(value) == 2 and isinstance(value[0], int)
                and isinstance(value[1], str)):
            problems.append(f'{name}.output() returned {value!r}, not a (int, str) tuple')
            return got
        got.append(value)
    return got
num = make('NumericProcessor')
quiet(num.ingest, [1, 2, 3])
first = drain(num, 2, 'NumericProcessor')
quiet(num.ingest, 3.14)
quiet(num.ingest, [-1, 2.5])
rest = drain(num, 4, 'NumericProcessor')
want = [(0, '1'), (1, '2'), (2, '3'), (3, '3.14'), (4, '-1'), (5, '2.5')]
if not problems and first + rest != want:
    problems.append(f'NumericProcessor: outputs {first + rest!r}, expected {want!r} '
                    '(oldest first, with its rank, as str)')
text = make('TextProcessor')
quiet(text.ingest, ['Hello', 'Nexus'])
quiet(text.ingest, 'World')
got = drain(text, 3, 'TextProcessor')
if not problems and got != [(0, 'Hello'), (1, 'Nexus'), (2, 'World')]:
    problems.append(f"TextProcessor: outputs {got!r}, expected [(0, 'Hello'), (1, 'Nexus'), (2, 'World')]")
log = make('LogProcessor')
quiet(log.ingest, LOGS)
got = drain(log, 2, 'LogProcessor')
if not problems:
    for index, (entry, item) in enumerate(zip(got, LOGS)):
        if entry[0] != index or item['log_level'] not in entry[1] or item['log_message'] not in entry[1]:
            problems.append(f'LogProcessor: output {entry!r}, expected ({index}, "NOTICE: Connection to server")')
done(problems)
"""

# ---- ex1 · DataStream ------------------------------------------------------
STREAM = PROCESSORS + f"""
BATCH = {BATCH}
problems = []
DS = getattr(mod, 'DataStream', None)
if not inspect.isclass(DS):
    done(['missing class DataStream'])
def drain(proc):
    got = []
    for _ in range(20):
        state, value, _ = quiet(proc.output)
        if state != 'ok' or not isinstance(value, tuple):
            break
        got.append(value[1])
    return got
stream = DS()
num = make('NumericProcessor')
quiet(stream.register_processor, num)
state, value, out = quiet(stream.process_stream, list(BATCH))
if state != 'ok':
    done([f'process_stream() raised {{state}}: {{value}}'])
if 'Hello world' not in out or 'five' not in out:
    problems.append('no error message for the elements no processor can handle')
got = drain(num)
if got != ['3.14', '-1', '2.71', '42']:
    problems.append(f'with only NumericProcessor registered it got {{got!r}}, expected 3.14, -1, 2.71, 42')
stream = DS()
procs = [make(n) for n in ('NumericProcessor', 'TextProcessor', 'LogProcessor')]
for proc in procs:
    quiet(stream.register_processor, proc)
state, value, out = quiet(stream.process_stream, list(BATCH))
if state != 'ok':
    done(problems + [f'process_stream() raised {{state}}: {{value}}'])
state, value, stats = quiet(stream.print_processors_stats)
if state != 'ok':
    problems.append(f'print_processors_stats() raised {{state}}: {{value}}')
elif not stats.strip():
    problems.append('print_processors_stats() printed nothing')
num, text, log = (drain(p) for p in procs)
if num != ['3.14', '-1', '2.71', '42']:
    problems.append(f'NumericProcessor got {{num!r}}')
if text != ['Hello world', 'Hi', 'five']:
    problems.append(f"TextProcessor got {{text!r}}, expected ['Hello world', 'Hi', 'five']")
if len(log) != 2 or 'WARNING' not in log[0] or 'INFO' not in log[1]:
    problems.append(f'LogProcessor got {{log!r}}, expected the WARNING then the INFO entry')
done(problems, actual=stats)
"""

STATS = PROCESSORS + f"""
BATCH = {BATCH}
import re
stream = getattr(mod, 'DataStream')()
procs = [make(n) for n in ('NumericProcessor', 'TextProcessor', 'LogProcessor')]
for proc in procs:
    quiet(stream.register_processor, proc)
quiet(stream.process_stream, list(BATCH))
for _ in range(3):
    quiet(procs[0].output)
state, value, out = quiet(stream.print_processors_stats)
problems = []
for word, total, left in (('numeric', 4, 1), ('text', 3, 3), ('log', 2, 2)):
    line = next((l for l in out.lower().splitlines() if word in l), '')
    numbers = [int(n) for n in re.findall(r'\\d+', line)]
    if total not in numbers or left not in numbers:
        problems.append(f'{{word}} line: {{line.strip()!r}}, expected {{total}} processed and {{left}} remaining')
done(problems, actual=out)
"""

# ---- ex2 · plugins ---------------------------------------------------------
PIPELINE = STREAM.split("stream = DS()")[0] + """
import typing
EP = getattr(mod, 'ExportPlugin', None)
if not inspect.isclass(EP):
    done(['missing class ExportPlugin'])
if typing.Protocol not in EP.__mro__ and not getattr(EP, '_is_protocol', False):
    problems.append('ExportPlugin must inherit from typing.Protocol')
class Catch:
    def __init__(self):
        self.calls = []
    def process_output(self, data):
        self.calls.append(list(data))
stream = DS()
procs = [make(n) for n in ('NumericProcessor', 'TextProcessor', 'LogProcessor')]
for proc in procs:
    quiet(stream.register_processor, proc)
quiet(stream.process_stream, list(BATCH))
catch = Catch()
state, value, _ = quiet(stream.output_pipeline, 3, catch)
if state != 'ok':
    done(problems + [f'output_pipeline(3, plugin) raised {state}: {value}'])
items = [item for call in catch.calls for item in call]
if any(not (isinstance(i, tuple) and len(i) == 2 and isinstance(i[0], int) and isinstance(i[1], str))
       for i in items):
    problems.append(f'process_output() got {catch.calls!r}: expected lists of (int, str) tuples')
want = {(0, '3.14'), (1, '-1'), (2, '2.71'), (0, 'Hello world'), (1, 'Hi'), (2, 'five')}
if not want <= set(items) or len(items) != 8:
    problems.append(f'output_pipeline(3, ...) sent {catch.calls!r}: expected 3 items from each processor '
                    '(2 from the log one)')
catch = Catch()
quiet(stream.output_pipeline, 5, catch)
items = [item for call in catch.calls for item in call]
if items != [(3, '42')]:
    problems.append(f'the next output_pipeline(5, ...) sent {items!r}, expected only [(3, "42")]')
done(problems)
"""

PLUGINS = """
import json, typing
problems = []
EP = getattr(mod, 'ExportPlugin', None)
found = {'csv': False, 'json': False}
outputs = []
for name, cls in vars(mod).items():
    if not inspect.isclass(cls) or cls is EP or not callable(getattr(cls, 'process_output', None)):
        continue
    if inspect.isabstract(cls) or typing.Protocol in cls.__mro__[1:2]:
        continue
    state, plugin, _ = quiet(cls)
    if state != 'ok':
        continue
    state, value, out = quiet(plugin.process_output, [(3, '42'), (4, '21')])
    outputs.append(f'{name}: {out.strip()[:120]!r}')
    for line in out.splitlines():
        if line.strip() == '42,21':
            found['csv'] = True
        try:
            data = json.loads(line)
        except ValueError:
            continue
        values = [str(v) for v in (data.values() if isinstance(data, dict) else data)] \\
            if isinstance(data, (dict, list)) else []
        if '42' in values and '21' in values:
            found['json'] = True
for kind, ok in found.items():
    if not ok:
        problems.append(f'no {kind.upper()} plugin: process_output([(3, "42"), (4, "21")]) must print '
                        + ('42,21' if kind == 'csv' else 'valid JSON with "42" and "21"'))
done(problems, actual='; '.join(outputs))
"""

EMPTY_OUTPUT = PROCESSORS + """
num = make('NumericProcessor')
state, value, _ = quiet(num.output)
raw = ('pop from empty list', 'list index out of range', 'deque', 'pop index out of range')
if state == 'ok':
    done([f'output() on an empty processor returned {value!r}: raise a clear exception'])
if state in ('IndexError', 'KeyError') and any(word in value for word in raw):
    done([f'output() on an empty processor lets a raw {state}: {value} escape: protect the stream '
          'with a clear message'])
done([])
"""

CSV_QUOTING = """
import csv, io, typing
EP = getattr(mod, 'ExportPlugin', None)
tricky = [(0, 'a,b'), (1, 'q"u'), (2, 'x')]
plugins = []
for name, cls in vars(mod).items():
    if not inspect.isclass(cls) or cls is EP or not callable(getattr(cls, 'process_output', None)):
        continue
    if inspect.isabstract(cls) or typing.Protocol in cls.__mro__[1:2]:
        continue
    state, plugin, _ = quiet(cls)
    if state != 'ok':
        continue
    state, value, out = quiet(plugin.process_output, [(3, '42'), (4, '21')])
    if any(line.strip() == '42,21' for line in out.splitlines()):
        plugins.append((name, plugin))
if not plugins:
    done(['no CSV plugin found'])
name, plugin = plugins[0]
state, value, out = quiet(plugin.process_output, tricky)
if state != 'ok':
    done([f'{name}.process_output({tricky!r}) raised {state}: {value}'])
rows = [row for line in out.splitlines() for row in csv.reader([line])]
if ['a,b', 'q"u', 'x'] not in rows:
    done([f'{name}: values with a comma or a quote give invalid CSV ({out.strip()!r}); quote them: '
          '"a,b","q""u",x'], actual=out.strip())
done([])
"""

# ---- ex3 · factories and capability ----------------------------------------
FACTORIES = """
import abc
problems = []
classes = {n: c for n in dir(mod) if not n.startswith('_') and inspect.isclass(c := getattr(mod, n))}
factories = {n: c for n, c in classes.items() if callable(getattr(c, 'create_base', None))
             and callable(getattr(c, 'create_evolved', None)) and not inspect.isabstract(c)}
if len(factories) < 2:
    done([f'ex3 exposes {len(factories)} concrete factory (create_base / create_evolved), 2 needed'])
entities = []
for name, cls in factories.items():
    state, factory, _ = quiet(cls)
    if state != 'ok':
        problems.append(f'{name}() raised {state}: {factory}')
        continue
    made = []
    for kind in ('create_base', 'create_evolved'):
        state, value, _ = quiet(getattr(factory, kind))
        if state != 'ok':
            problems.append(f'{name}.{kind}() raised {state}: {value}')
        else:
            made.append(value)
            entities.append((name, kind, value))
    if len(made) == 2 and type(made[0]) is type(made[1]):
        problems.append(f'{name}: base and evolved entities are the same class')
roots = {c for _, _, e in entities for c in type(e).__mro__
         if inspect.isabstract(c) and 'attack' in c.__abstractmethods__}
caps = {c for _, _, e in entities for c in type(e).__mro__
        if inspect.isabstract(c) and {'transform', 'revert'} <= c.__abstractmethods__}
capable = [x for x in entities if any(isinstance(x[2], c) for c in caps)]
plain = [x for x in entities if x not in capable]
def says(fn):
    state, value, out = quiet(fn)
    return value if state == 'ok' and isinstance(value, str) and value.strip() else None
"""

EX3_DESIGN = FACTORIES + """
exposed = [n for n, c in classes.items() if callable(getattr(c, 'attack', None)) and not inspect.isabstract(c)]
if exposed:
    problems.append(f'ex3 exposes concrete entities {exposed}: only the factories may be exposed')
bases = {b for c in factories.values() for b in c.__mro__[1:]
         if inspect.isabstract(b) and {'create_base', 'create_evolved'} <= b.__abstractmethods__}
if not bases:
    problems.append('no abstract CreatureFactory (ABC with abstract create_base() and create_evolved())')
if not roots:
    problems.append('no abstract Creature class with an abstract attack()')
for root in roots:
    if not issubclass(root, abc.ABC) or 'describe' in root.__abstractmethods__:
        problems.append(f'{root.__name__}: an ABC with abstract attack() and a concrete describe()')
if not caps:
    problems.append('no TransformCapability (ABC with abstract transform() and revert())')
for cap in caps:
    if any(issubclass(cap, root) for root in roots):
        problems.append(f'{cap.__name__} inherits from the Creature class: a capability must not')
if not capable or not plain:
    problems.append('expected one factory of plain entities and one of entities with the transform capability')
for name, kind, entity in entities:
    for method in ('describe', 'attack'):
        if says(getattr(entity, method, None) or (lambda: None)) is None:
            problems.append(f'{name}.{kind}().{method}() must return a non-empty str')
done(problems)
"""

EX3_TRANSFORM = FACTORIES + """
if not capable:
    done(['no entity with the transform capability'])
for name, kind, entity in capable:
    before = says(entity.attack)
    state, value, _ = quiet(entity.transform)
    if state != 'ok':
        problems.append(f'{name}.{kind}().transform() raised {state}: {value}')
        continue
    during = says(entity.attack)
    quiet(entity.revert)
    after = says(entity.attack)
    if during == before:
        problems.append(f'{name}.{kind}(): attack() is the same once transformed ({before!r})')
    if after != before:
        problems.append(f'{name}.{kind}(): after revert(), attack() is {after!r} instead of {before!r}')
done(problems)
"""


def _demo(script: str, transformed: bool) -> str:
    """Run battle.py / capacitor.py; the entities' texts must be in its output."""
    return FACTORIES + f"""
import runpy
want = []
for name, kind, entity in (capable if {transformed!r} else entities):
    if {transformed!r} or kind == 'create_base' or {script!r} == 'battle.py':
        want += [says(entity.describe), says(entity.attack)]
    if {transformed!r}:
        quiet(entity.transform)
        want.append(says(entity.attack))
        quiet(entity.revert)
state, value, out = quiet(lambda: runpy.run_path({script!r}, run_name='__main__'))
if state not in ('ok', 'SystemExit'):
    done([f'{script} crashed: {{state}}: {{value}}'], actual=out[-300:])
missing = [w for w in want if w and w not in out]
done([f'{script} does not show {{missing[0]!r}}'] if missing else [], actual=out[-300:])
"""


# ---- ex4 · strategies ------------------------------------------------------
STRATEGIES = """
import importlib
ex3 = importlib.import_module('ex3')
strategy_mod = mod
mod = ex3
""" + FACTORIES + """
mod = strategy_mod
problems = []
strategies = {n: c for n in dir(mod) if not n.startswith('_') and inspect.isclass(c := getattr(mod, n))
              and callable(getattr(c, 'act', None)) and callable(getattr(c, 'is_valid', None))}
concrete = {n: c for n, c in strategies.items() if not inspect.isabstract(c)}
if not any({'act', 'is_valid'} <= getattr(c, '__abstractmethods__', frozenset()) for c in strategies.values()) \\
        and not any(inspect.isabstract(b) and {'act', 'is_valid'} <= b.__abstractmethods__
                    for c in concrete.values() for b in c.__mro__):
    problems.append('no abstract BattleStrategy (ABC with abstract act() and is_valid())')
normal, aggressive = [], []
for name, cls in concrete.items():
    state, strategy, _ = quiet(cls)
    if state != 'ok':
        problems.append(f'{name}() raised {state}: {strategy}')
        continue
    valid = {id(e): quiet(strategy.is_valid, e)[1] for _, _, e in entities}
    if all(v is True for v in valid.values()):
        normal.append((name, strategy))
    elif all(valid[id(e)] is True for _, _, e in capable) and all(valid[id(e)] is False for _, _, e in plain):
        aggressive.append((name, strategy))
if not normal:
    problems.append('no strategy valid for every entity (NormalStrategy)')
if not aggressive:
    problems.append('no strategy valid only for the entities with the transform capability (AggressiveStrategy)')
def act(strategy, entity):
    count = len(required(strategy.act))
    others = [e for _, _, e in entities if e is not entity]
    return quiet(strategy.act, *([entity] + others)[:count])
"""

EX4_ACT = STRATEGIES + """
for name, strategy in normal[:1]:
    for _, kind, entity in plain[:1]:
        state, value, out = act(strategy, entity)
        attack = says(entity.attack)
        if state != 'ok':
            problems.append(f'{name}.act({kind} entity) raised {state}: {value}')
        elif attack not in out + str(value):
            problems.append(f'{name}.act() does not attack ({attack!r} not shown)')
for name, strategy in aggressive[:1]:
    for _, kind, entity in capable[:1]:
        before = says(entity.attack)
        quiet(entity.transform)
        boosted = says(entity.attack)
        quiet(entity.revert)
        state, value, out = act(strategy, entity)
        if state != 'ok':
            problems.append(f'{name}.act() raised {state}: {value}')
        elif boosted not in out + str(value):
            problems.append(f'{name}.act() must transform, attack, then revert ({boosted!r} not shown)')
        if says(entity.attack) != before:
            problems.append(f'{name}.act() does not revert the entity')
    for _, kind, entity in plain[:1]:
        state, value, out = act(strategy, entity)
        if state == 'ok':
            problems.append(f'{name}.act() on a plain entity must raise an exception')
        elif state in dir(__builtins__) or state in ('Exception', 'ValueError', 'TypeError'):
            problems.append(f'{name}.act() raised a built-in {state}: a dedicated exception is expected')
done(problems)
"""


def _isinstance_only(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """"A strategy checks capabilities with isinstance, never the concrete family"."""
    import ast
    used = False
    for path in sorted((directory / "ex4").glob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError) as exc:
            return PyOutcome(False, f"{path.name}: {exc}")
        used |= any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "isinstance"
                    for node in ast.walk(tree))
    return PyOutcome(used, "" if used else "no isinstance() in ex4/: is_valid() checks the capability with it")


def _runs(script: str, needles: tuple[str, ...] = ()):
    def check(stdout: str) -> list[str]:
        return [f"{needle!r} not printed" for needle in needles if needle.lower() not in stdout.lower()]
    return _script(script, check)


def _suites(prefix: dict[str, str]) -> tuple[PySuite, ...]:
    def at(key: str, name: str) -> str:
        return f"{prefix[key]}/{name}" if prefix.get(key) else name
    t0, t1, t2 = at("ex0", "data_processor.py"), at("ex1", "data_stream.py"), at("ex2", "data_pipeline.py")
    return (
        PySuite("ex0", "ex0 · data_processor", (t0,), aliases=("0", "processor"), cases=(
            PyTestCase("ABC hierarchy", "hiérarchie ABC", _module(t0, HIERARCHY, "DataProcessor / 3 processors")),
            PyTestCase("validate()", "validate()", _module(t0, VALIDATE, "validate(valid / invalid data)")),
            PyTestCase("ingest() of invalid data raises", "ingest() de données invalides lève",
                       _module(t0, INGEST_INVALID, "ingest('foo') without validate()")),
            PyTestCase("output(): oldest first, rank", "output() : plus ancien d'abord, rang",
                       _module(t0, OUTPUT, "ingest() then output()")),
            PyTestCase("output() on an empty processor", "output() sur un processeur vide",
                       _module(t0, EMPTY_OUTPUT, "NumericProcessor().output()"), speculative=True),
            PyTestCase("runs without crashing", "s'exécute sans planter", _runs(t0)),
        )),
        PySuite("ex1", "ex1 · data_stream", (t1,), aliases=("1", "stream"), cases=(
            PyTestCase("routes the stream", "route le flux", _module(t1, STREAM, f"process_stream({BATCH[:40]}...)")),
            PyTestCase("statistics", "statistiques", _module(t1, STATS, "print_processors_stats()"),
                       speculative=True),
            PyTestCase("runs without crashing", "s'exécute sans planter", _runs(t1)),
        )),
        PySuite("ex2", "ex2 · data_pipeline", (t2,), aliases=("2", "pipeline"), cases=(
            PyTestCase("output_pipeline() + Protocol", "output_pipeline() + Protocol",
                       _module(t2, PIPELINE, "output_pipeline(3, plugin)")),
            PyTestCase("CSV and JSON plugins", "plugins CSV et JSON",
                       _module(t2, PLUGINS, "process_output([(3, '42'), (4, '21')])")),
            PyTestCase("CSV quotes commas and quotes", "le CSV échappe virgules et guillemets",
                       _module(t2, CSV_QUOTING, "process_output([(0, 'a,b'), (1, 'q\"u'), (2, 'x')])"),
                       speculative=True),
            PyTestCase("runs without crashing", "s'exécute sans planter", _runs(t2)),
        )),
        PySuite("ex3", "ex3 · factories", ("ex3/__init__.py", "battle.py", "capacitor.py"), aliases=("3", "battle"),
                cases=(
            PyTestCase("abstract factory, capability", "fabrique abstraite, capacité",
                       _module("battle.py", EX3_DESIGN, "import ex3", package="ex3")),
            PyTestCase("transform / revert", "transform / revert",
                       _module("battle.py", EX3_TRANSFORM, "transform(), attack(), revert()", package="ex3")),
            PyTestCase("battle.py", "battle.py",
                       _module("battle.py", _demo("battle.py", False), "python3 battle.py", package="ex3")),
            PyTestCase("capacitor.py", "capacitor.py",
                       _module("battle.py", _demo("capacitor.py", True), "python3 capacitor.py", package="ex3")),
        )),
        PySuite("ex4", "ex4 · strategies", ("ex4/__init__.py", "tournament.py"), aliases=("4", "tournament"),
                cases=(
            PyTestCase("normal / aggressive strategies", "stratégies normale / agressive",
                       _module("tournament.py", EX4_ACT, "act() / is_valid()", package="ex4")),
            PyTestCase("capabilities checked with isinstance", "capacités vérifiées avec isinstance",
                       _isinstance_only),
            PyTestCase("tournament.py", "tournament.py", _runs("tournament.py", ("abort",))),
        )),
    )


ROOT_LAYOUT: dict[str, str] = {}
FOLDER_LAYOUT = {"ex0": "ex0", "ex1": "ex1", "ex2": "ex2"}


@dataclass(frozen=True)
class Py05Project(PythonProject):
    """Picks the layout of the folder: the subject's (ex0-ex4, ex0-ex2 at the
    root) or the older one (ex0/ ex1/ ex2/ folders, three exercises; ex3 and
    ex4 only when the folder has them)."""
    folders: PythonProject | None = None
    folders_full: PythonProject | None = None
    # which layout auto-detection recognises: "folders" (v3.1, py05) or
    # "root" (v1.0, py06b); an explicit key accepts both
    detects: str = "both"

    def layout(self, directory: Path) -> PythonProject:
        if self.folders and not (directory / "data_processor.py").is_file() \
                and any((directory / f"ex{n}").is_dir() for n in range(3)):
            later = ("ex3", "ex4", "battle.py", "capacitor.py", "tournament.py")
            if self.folders_full and any((directory / name).exists() for name in later):
                return self.folders_full
            return self.folders
        return self

    def matches(self, directory: Path, *, ignore_hidden: bool = False) -> bool:
        root = self.detects != "folders" and PythonProject.matches(self, directory)
        folders = self.detects != "root" and bool(self.folders and self.folders.matches(directory)) \
            and not (directory / "data_processor.py").is_file()
        return bool(root or folders)

    def validate(self, ctx: Context) -> None:
        chosen = self.layout(ctx.options.directory)
        # an explicit key runs either layout: only detection is restricted
        PythonProject.validate(replace(self, detects="both") if chosen is self else chosen, ctx)

    def checks(self, ctx: Context) -> None:
        PythonProject.checks(self.layout(ctx.options.directory), ctx)

    def run(self, ctx: Context) -> int:
        return PythonProject.run(self.layout(ctx.options.directory), ctx)


_BASE = PythonProject(key="py05", name="python-module-05", header="", subject="1.0",
                      aliases=("python05", "python-module-05", "code_nexus"),
                      specs=_specs(ROOT_LAYOUT), suites=_suites(ROOT_LAYOUT), check_naming_conventions=True)
_FULL = replace(_BASE, specs=_specs(FOLDER_LAYOUT), suites=_suites(FOLDER_LAYOUT))
# the older subject (v3.1, "Polymorphic Data Streams in the Digital Matrix"):
# ex0/ ex1/ ex2/ folders, no ex3 / ex4, and every builtin (eval and exec too)
_OLD = replace(_FULL, subject="3.1", suites=_FULL.suites[:3],
               specs=tuple(replace(spec, authorized=BUILTIN_NAMES) for spec in _FULL.specs[:3]))
_FIELDS = {f: getattr(_BASE, f) for f in _BASE.__dataclass_fields__}
# python-module-05 is the v3.1 subject (ex0/ ex1/ ex2/ folders) ...
PROJECT = Py05Project(**_FIELDS, folders=_OLD, folders_full=_FULL, detects="folders")
# ... and python-module-06b the v1.0 one (ex0-ex2 at the root, ex3/ and ex4/)
PY06B = Py05Project(**{**_FIELDS, "key": "py06b", "name": "python-module-06b",
                       "aliases": ("python06b", "python-module-06b")},
                    folders=_OLD, folders_full=_FULL, detects="root")
