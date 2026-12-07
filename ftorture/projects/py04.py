"""python-module-04 (Data Archivist, v3.0): files.

ex0 read a file given on the command line (cat-like, errors handled), ex1 the
same plus a '#' at the end of each line saved to a file named with input(),
ex2 errors on stderr with a [STDERR] prefix and no input(), ex3
secure_archive() with the with statement.

Every script runs in a private temporary folder holding the subject's
ancient_fragment.txt and a few traps (an unreadable file, a folder, invalid
UTF-8...), so nothing is written into your repository. `with` is forbidden
before ex3 ("You must not use it before then"), input() is forbidden in ex2.
"""
import ast
import os
from pathlib import Path
import shutil
import sys
import tempfile

from .py03 import _ast, _module
from .python import PyOutcome, PySuite, PyTestCase, PythonProject, run_python_subprocess
from ..runtime import Context
from ..subject.python import BUILTIN_EXCEPTIONS, ExerciseSpec

# "standard types and collections are allowed, along with all their methods"
TYPES = frozenset({"str", "int", "float", "list", "dict", "set", "tuple"}) | BUILTIN_EXCEPTIONS


def _spec(key: str, file: str, builtins: set[str], imports: set[str], functions: tuple[str, ...] = ()
          ) -> ExerciseSpec:
    return ExerciseSpec(key, key, (file,), authorized=frozenset(builtins) | TYPES, allowed_imports=frozenset(imports),
                        allow_classes=True, allow_main_block=True, require_type_hints=True,
                        expected_functions=functions)


SPECS: tuple[ExerciseSpec, ...] = (
    _spec("ex0", "ft_ancient_text.py", {"len", "open", "print"}, {"sys", "typing"}),
    _spec("ex1", "ft_archive_creation.py", {"len", "open", "print", "input"}, {"sys", "typing"}),
    _spec("ex2", "ft_stream_management.py", {"len", "open", "print"}, {"sys", "typing"}),
    _spec("ex3", "ft_vault_security.py", {"open", "print"}, set(), ("secure_archive",)),
)

FRAGMENT = ("[FRAGMENT 001] Digital preservation protocols established 2087\n"
            "[FRAGMENT 002] Knowledge must survive the entropy wars\n"
            "[FRAGMENT 003] Every byte saved is a victory against oblivion\n")
ROOT_USER = hasattr(os, "geteuid") and os.geteuid() == 0     # chmod 000 does not stop root


def _sandbox(rel: str, check, args: tuple[str, ...] = (), stdin: str | None = None):
    """Run python3 <file> [args] in a temporary folder with the test files;
    check(stdout, stderr, folder) -> problems. A traceback or a timeout is a
    crash ("handle exceptions gracefully to avoid crashes")."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        name = Path(rel).name
        shown = f"python3 {name} {' '.join(args)}".strip() + (f" <<< {stdin!r}" if stdin is not None else "")
        with tempfile.TemporaryDirectory(prefix="ftorture-py04-") as tmp:
            folder = Path(tmp)
            shutil.copy(directory / rel, folder / name)
            (folder / "ancient_fragment.txt").write_text(FRAGMENT, encoding="utf-8")
            (folder / "old_archive.txt").write_text("old junk that must disappear\nmore junk\n", encoding="utf-8")
            (folder / "empty.txt").touch()
            (folder / "binary.txt").write_bytes(b"\xff\xfe\x00 not utf-8 \xc3\n")
            (folder / "a_folder").mkdir()
            locked = folder / "locked.txt"
            locked.write_text("secret\n", encoding="utf-8")
            locked.chmod(0)
            try:
                status, stdout, stderr = run_python_subprocess(ctx, [sys.executable, name, *args], cwd=folder,
                                                               stdin=stdin, timeout=timeout)
                if status == 124:
                    return PyOutcome(False, f"timeout ({timeout}s)", input_desc=shown, timed_out=True)
                if "Traceback (most recent call last)" in stderr:
                    return PyOutcome(False, "the program crashed: " + stderr.strip().splitlines()[-1],
                                     input_desc=shown, actual=stderr.strip()[-400:])
                problems = check(stdout, stderr, folder)
            finally:
                locked.chmod(0o600)
        if problems:
            return PyOutcome(False, "; ".join(problems[:3]), input_desc=shown,
                             actual=(stdout + ("\n[stderr]\n" + stderr if stderr.strip() else "")).strip()[-500:])
        return PyOutcome(True)
    return runner


def _says(*needles: str, where: str = "any"):
    """The output (stdout, stderr or both) contains every needle."""
    def check(stdout: str, stderr: str, folder: Path) -> list[str]:
        text = {"out": stdout, "err": stderr}.get(where, stdout + stderr)
        return [f"{n!r} not printed" + ("" if where == "any" else f" on {'stdout' if where == 'out' else 'stderr'}")
                for n in needles if n not in text]
    return check


def _cat(stdout: str, stderr: str, folder: Path) -> list[str]:
    problems = []
    if FRAGMENT.rstrip("\n") not in stdout:
        problems.append("the file content is not printed as it is (like cat)")
    if "closed" not in stdout.lower():
        problems.append("no 'File ... closed.' message")
    return problems


def _transformed(stdout: str) -> list[str]:
    want = "\n".join(line + "#" for line in FRAGMENT.splitlines())
    return [] if want in stdout else ["the transformed content (a '#' at the end of each line) is not printed"]


def _saved(target: str, *, not_saved: bool = False):
    def check(stdout: str, stderr: str, folder: Path) -> list[str]:
        problems = _cat(stdout, stderr, folder) + _transformed(stdout)
        path = folder / target
        want = [line + "#" for line in FRAGMENT.splitlines()]
        if not_saved:
            if "not sav" not in stdout.lower():
                problems.append("no 'Not saving data.' message")
            return problems
        if not path.is_file():
            return problems + [f"{target} was not created"]
        got = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if got != want:
            problems.append(f"{target} holds {got[:3]!r}, expected {want!r} (created or replaced)")
        return problems
    return check


def _no_with(tree: ast.Module) -> str:
    """`with` is introduced in ex3: "You must not use it before then"; the
    file must be closed with close()."""
    if any(isinstance(node, (ast.With, ast.AsyncWith)) for node in ast.walk(tree)):
        return "the with statement is used (only allowed from ex3)"
    closes = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "close"
                 for node in ast.walk(tree))
    return "" if closes else "the file is never closed with close()"


def _no_input(tree: ast.Module) -> str:
    if any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "input"
           for node in ast.walk(tree)):
        return "input() is used (ex2: read the user input from sys.stdin)"
    return _no_with(tree)


def _uses_with(tree: ast.Module) -> str:
    function = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "secure_archive"),
                    None)
    if function is None:
        return "missing secure_archive()"
    return "" if any(isinstance(n, ast.With) for n in ast.walk(function)) else \
        "secure_archive() does not open the file with the with statement"


def _stderr_errors(missing: str):
    """ex2: the error goes to stderr, prefixed, and not to stdout."""
    def check(stdout: str, stderr: str, folder: Path) -> list[str]:
        problems = []
        if "[STDERR]" not in stderr:
            problems.append("no '[STDERR] ...' error message on stderr")
        if missing not in stderr:
            problems.append(f"the error ({missing}) is not on stderr")
        if "Errno" in stdout:
            problems.append("the error message is printed on stdout too")
        return problems
    return check


def _exact(rel: str, out: str, args: tuple[str, ...] = (), stdin: str | None = None, err: str = ""):
    """The subject's example, line for line (▲: "you may customize messages")."""
    def check(stdout: str, stderr: str, folder: Path) -> list[str]:
        for got_text, want_text, stream in ((stdout, out, "stdout"), (stderr, err, "stderr")):
            got = [line.rstrip() for line in got_text.strip().splitlines()]
            want = want_text.strip().splitlines()
            if got != want:
                line = next((i for i, (g, w) in enumerate(zip(got, want)) if g != w), min(len(got), len(want)))
                return [f"{stream} line {line + 1}: {got[line] if line < len(got) else '(nothing)'!r}, "
                        f"subject: {want[line] if line < len(want) else '(nothing)'!r}"]
        return []
    return _sandbox(rel, check, args, stdin)


def _secure_archive(rel: str):
    code = """
import os, tempfile
fn = get('secure_archive')
tmp = tempfile.mkdtemp(prefix='ftorture-py04-')
regular = os.path.join(tmp, 'regular.txt')
with open(regular, 'w') as f:
    f.write('[FRAGMENT 001] alpha\\n[FRAGMENT 002] beta\\n')
problems = []
def call(*args):
    state, value, _ = quiet(fn, *args)
    if state != 'ok':
        problems.append(f'secure_archive{args!r} raised {state}: {value}')
        return None
    if not (type(value) is tuple and len(value) == 2 and isinstance(value[0], bool) and isinstance(value[1], str)):
        problems.append(f'secure_archive{args!r} returned {value!r}, not a (bool, str) tuple')
        return None
    return value
value = call(os.path.join(tmp, 'nope.txt'))
if value and (value[0] or 'Errno 2' not in value[1]):
    problems.append(f'reading a missing file: {value!r}, expected (False, "[Errno 2] ...")')
value = call(regular)
if value and value != (True, '[FRAGMENT 001] alpha\\n[FRAGMENT 002] beta\\n'):
    problems.append(f'reading a file: {value!r}, expected (True, <its content>)')
value = call(os.path.join(tmp))
if value and value[0]:
    problems.append(f'reading a folder: {value!r}, expected (False, <error>)')
if os.geteuid() != 0:
    locked = os.path.join(tmp, 'locked.txt')
    with open(locked, 'w') as f:
        f.write('x')
    os.chmod(locked, 0)
    value = call(locked)
    if value and (value[0] or 'Errno 13' not in value[1]):
        problems.append(f'reading an unreadable file: {value!r}, expected (False, "[Errno 13] ...")')
target = os.path.join(tmp, 'written.txt')
mode = None
for action in ('w', 'write', 'W', 'WRITE', 'Write', 1, '1', 2, '2', True):
    with open(target, 'w') as f:
        f.write('old content')
    state, value, _ = quiet(fn, target, action, 'NEW\\ncontent\\n')
    with open(target) as f:
        written = f.read()
    if state == 'ok' and written == 'NEW\\ncontent\\n' and type(value) is tuple and value[:1] == (True,):
        mode = action
        break
if mode is None:
    problems.append('no secure_archive(name, ACTION, content) call wrote (and replaced) the file '
                    '(tried "w", "write", 1, 2, True...)')
else:
    value = call(os.path.join(tmp, 'no_such_dir', 'x.txt'), mode, 'data')
    if value and value[0]:
        problems.append(f'writing into a missing folder: {value!r}, expected (False, <error>)')
done(problems)
"""
    return _module(rel, code, "secure_archive(missing / file / folder / locked), then (name, 'w', content)")


T0, T1 = "ex0/ft_ancient_text.py", "ex1/ft_archive_creation.py"
T2, T3 = "ex2/ft_stream_management.py", "ex3/ft_vault_security.py"
WORDING = ("same text as the subject", "même texte que le sujet")
NOT_FOUND = "Error opening file 'foo': [Errno 2] No such file or directory: 'foo'"
SHOWN = ("Accessing file 'ancient_fragment.txt'\n---\n\n" + FRAGMENT + "\n---\nFile 'ancient_fragment.txt' closed.")
TRANSFORMED = "\n".join(line + "#" for line in FRAGMENT.splitlines())

SUITES: tuple[PySuite, ...] = (
    PySuite("ex0", "ex0 · ft_ancient_text", (T0,), aliases=("0", "ancient"), cases=(
        PyTestCase("no argument: usage", "sans argument : usage", _sandbox(T0, _says("Usage"))),
        PyTestCase("reads like cat", "lit comme cat", _sandbox(T0, _cat, ("ancient_fragment.txt",))),
        PyTestCase("missing file", "fichier absent", _sandbox(T0, _says("[Errno 2]", "foo"), ("foo",))),
        PyTestCase("unreadable file", "fichier illisible",
                   _sandbox(T0, _says() if ROOT_USER else _says("[Errno 13]"), ("locked.txt",))),
        PyTestCase("a folder", "un dossier",
                   _sandbox(T0, _says("a_folder"), ("a_folder",))),
        PyTestCase("an empty file", "un fichier vide", _sandbox(T0, _says("closed"), ("empty.txt",))),
        PyTestCase("not UTF-8", "pas de l'UTF-8", _sandbox(T0, _says(), ("binary.txt",)), speculative=True),
        PyTestCase("no with, close()", "pas de with, close()", _ast(T0, _no_with)),
        PyTestCase(*WORDING, _exact(T0, "=== Cyber Archives Recovery ===\n" + SHOWN, ("ancient_fragment.txt",)),
                   speculative=True),
    )),
    PySuite("ex1", "ex1 · ft_archive_creation", (T1,), aliases=("1", "archive"), cases=(
        PyTestCase("empty name: not saved", "nom vide : pas sauvé",
                   _sandbox(T1, _saved("", not_saved=True), ("ancient_fragment.txt",), "\n")),
        PyTestCase("saves a new file", "sauve un nouveau fichier",
                   _sandbox(T1, _saved("new_fragment.txt"), ("ancient_fragment.txt",), "new_fragment.txt\n")),
        PyTestCase("replaces an existing file", "remplace un fichier existant",
                   _sandbox(T1, _saved("old_archive.txt"), ("ancient_fragment.txt",), "old_archive.txt\n")),
        PyTestCase("missing file", "fichier absent", _sandbox(T1, _says("[Errno 2]"), ("foo",), "\n")),
        PyTestCase("cannot save there", "impossible de sauver là",
                   _sandbox(T1, _says("no_dir"), ("ancient_fragment.txt",), "no_dir/x.txt\n")),
        PyTestCase("end of input (Ctrl-D)", "fin d'entrée (Ctrl-D)",
                   _sandbox(T1, _says(), ("ancient_fragment.txt",), ""), speculative=True),
        PyTestCase("no with, close()", "pas de with, close()", _ast(T1, _no_with)),
        PyTestCase(*WORDING, _exact(T1, "=== Cyber Archives Recovery & Preservation ===\n" + SHOWN
                                    + "\n\nTransform data:\n---\n\n" + TRANSFORMED + "\n\n---\n"
                                    "Enter new file name (or empty): Not saving data.", ("ancient_fragment.txt",),
                                    "\n"), speculative=True),
    )),
    PySuite("ex2", "ex2 · ft_stream_management", (T2,), aliases=("2", "stream"), cases=(
        PyTestCase("errors on stderr", "erreurs sur stderr", _sandbox(T2, _stderr_errors("[Errno 2]"), ("foo",))),
        PyTestCase("save error on stderr", "erreur de sauvegarde sur stderr",
                   _sandbox(T2, _stderr_errors("no_dir"), ("ancient_fragment.txt",), "no_dir/x.txt\n")),
        PyTestCase("saves from sys.stdin", "sauve depuis sys.stdin",
                   _sandbox(T2, _saved("new_fragment.txt"), ("ancient_fragment.txt",), "new_fragment.txt\n")),
        PyTestCase("empty name: not saved", "nom vide : pas sauvé",
                   _sandbox(T2, _saved("", not_saved=True), ("ancient_fragment.txt",), "\n")),
        PyTestCase("no input(), no with", "pas d'input(), pas de with", _ast(T2, _no_input)),
        PyTestCase(*WORDING, _exact(T2, "=== Cyber Archives Recovery & Preservation ===\nAccessing file 'foo'",
                                    ("foo",), err="[STDERR] " + NOT_FOUND), speculative=True),
    )),
    PySuite("ex3", "ex3 · ft_vault_security", (T3,), aliases=("3", "vault"), cases=(
        PyTestCase("secure_archive() read / write", "secure_archive() lit / écrit", _secure_archive(T3)),
        PyTestCase("with statement", "instruction with", _ast(T3, _uses_with)),
        PyTestCase("runs without crashing", "s'exécute sans planter",
                   _sandbox(T3, _says("(False,", "(True,"))),
    )),
)

PROJECT = PythonProject(
    key="py04",
    name="python-module-04",
    header="",
    subject="3.0",
    aliases=("python04", "python-module-04", "data_archivist"),
    specs=SPECS,
    suites=SUITES,
    check_naming_conventions=True,
)
