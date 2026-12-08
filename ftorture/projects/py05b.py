"""python-module-05b (The Codex, v1.0): environments, packages and imports.

ex0 the sealed laboratory: ex0/construct.py (inside / outside a virtual
environment) and ex0/loading.py (reagents declared in requirements.txt and
pyproject.toml, versions, pip vs Poetry); ex1 the oracle: ex1/oracle.py
(python-dotenv, .env, the environment wins over .env, development vs
production); ex2-ex4 one package tree at the root: elements.py and alchemy/
(what __init__.py exposes), potions and the transmutation subpackage
(absolute and relative imports), the grimoire (a light pair of modules that
need each other and survive, a dark pair that explodes on a circular import).

construct.py runs twice: with the global interpreter (VIRTUAL_ENV removed)
and inside a fresh `python3 -m venv --without-pip lab_env` (VIRTUAL_ENV and
PATH set as `activate` does). loading.py runs in that empty venv (no
reagent: it must not crash) and, when an interpreter of this machine has the
declared reagents, with them. oracle.py runs on a copy of ex1/ with a .env
written by the tester (python-dotenv of this machine, or a minimal stand-in
if it is not installed). The scripts of ex2-ex4 run from the root, as in the
subject. The exact wording of the examples is a ▲.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from .python import PyOutcome, PySuite, PyTestCase, PythonProject, run_python_subprocess
from ..runtime import Context
from ..subject.python import BUILTIN_NAMES, ExerciseSpec

ALL_BUILTINS = BUILTIN_NAMES - {"eval", "exec"}
CONFIG = ("MATRIX_MODE", "DATABASE_URL", "API_KEY", "LOG_LEVEL", "ZION_ENDPOINT")


def _spec(key: str, directory: str, files: tuple[str, ...], imports: set[str], *, packages: tuple[str, ...] = (),
          local: bool = False, expected: frozenset[str] = frozenset()) -> ExerciseSpec:
    return ExerciseSpec(key, directory, files, authorized=ALL_BUILTINS, allowed_imports=frozenset(imports),
                        allow_classes=True, allow_main_block=True, require_type_hints=True, packages=packages,
                        allow_local_imports=local, mypy_expected=expected)


GRIMOIRE = tuple(f"alchemy/grimoire/{name}.py" for name in
                 ("__init__", "light_spellbook", "light_validator", "dark_spellbook", "dark_validator"))
SPECS: tuple[ExerciseSpec, ...] = (
    _spec("ex0", "ex0", ("construct.py", "loading.py", "requirements.txt", "pyproject.toml"),
          {"os", "sys", "site", "importlib", "pandas", "numpy"}),
    _spec("ex1", "ex1", ("oracle.py", "requirements.txt", ".env.example", ".gitignore"), {"os", "sys", "dotenv"}),
    # ft_alembic_1.py calls the hidden create_earth() on purpose: mypy [attr-defined]
    _spec("ex2", "", ("elements.py", "alchemy/__init__.py", "alchemy/elements.py", "ft_alembic_0.py",
                      "ft_alembic_1.py"), set(), local=True, expected=frozenset({"attr-defined"})),
    _spec("ex3", "", ("alchemy/potions.py", "alchemy/transmutation/__init__.py", "alchemy/transmutation/recipes.py",
                      "ft_distillation_0.py", "ft_transmutation_0.py"), set(), packages=("alchemy/transmutation",),
          local=True),
    _spec("ex4", "", (*GRIMOIRE, "ft_kaboom_0.py", "ft_kaboom_1.py"), set(), packages=("alchemy/grimoire",),
          local=True),
)

FIRE, WATER = "Fire element created", "Water element created"
EARTH, AIR = "Earth element created", "Air element created"
HEALING = f"Healing potion brewed with '{EARTH}' and '{AIR}'"
STRENGTH = f"Strength potion brewed with '{FIRE}' and '{WATER}'"
GOLD = f"Recipe transmuting Lead to Gold: brew '{AIR}' and '{STRENGTH}' mixed with '{FIRE}'"


# ---- running ---------------------------------------------------------------
def _run(ctx: Context, cwd: Path, args: list[str], timeout: int, *, python: str | None = None,
         env: dict[str, str] | None = None, drop: tuple[str, ...] = ()) -> tuple[int, str, str]:
    return run_python_subprocess(ctx, [python or sys.executable, *args], cwd=cwd, timeout=timeout,
                                 extra_env=env, drop_env=("PYTHONPATH", "PYTHONHOME", *drop))


def _crash(status: int, stdout: str, stderr: str, shown: str, timeout: int) -> PyOutcome | None:
    if status == 124:
        return PyOutcome(False, f"timeout ({timeout}s)", input_desc=shown, timed_out=True)
    if status != 0 or "Traceback" in stderr:
        err = (stderr.strip().splitlines() or [f"exit {status}"])[-1]
        return PyOutcome(False, f"the program crashed: {err}", input_desc=shown, actual=stderr.strip()[-400:])
    return None


def _missing(output: str, needles: tuple[str, ...]) -> list[str]:
    low = output.lower()
    return [f"{needle!r} not shown" for needle in needles if needle.lower() not in low]


def _outcome(problems: list[str], shown: str, output: str = "") -> PyOutcome:
    return PyOutcome(not problems, "; ".join(problems[:3]), input_desc=shown, actual=output.strip()[-500:])


# the interpreter outside any virtual environment
def _global_python() -> str:
    if sys.prefix == sys.base_prefix:
        return sys.executable
    version = f"python{sys.version_info.major}.{sys.version_info.minor}"
    for name in (version, "python3"):
        candidate = Path(sys.base_prefix) / "bin" / name
        if candidate.is_file():
            return str(candidate)
    return shutil.which("python3", path=os.defpath) or sys.executable


_LAB: dict[str, tuple[Path | None, str]] = {}
_LAB_LOCK = threading.Lock()


def _lab(ctx: Context) -> tuple[Path | None, str]:
    """A fresh `python3 -m venv --without-pip lab_env` (once per run)."""
    root = ctx.build / "lab"
    with _LAB_LOCK:
        if str(root) not in _LAB:
            shutil.rmtree(root, ignore_errors=True)
            root.mkdir(parents=True, exist_ok=True)
            env = root / "lab_env"
            result = subprocess.run([_global_python(), "-m", "venv", "--without-pip", str(env)], env=ctx.env,
                                    capture_output=True, text=True, check=False)
            ok = result.returncode == 0 and (env / "bin/python").exists()
            _LAB[str(root)] = (env if ok else None, "" if ok else (result.stderr.strip().splitlines() or ["?"])[-1])
        return _LAB[str(root)]


def _inside(env: Path) -> dict[str, str]:
    """What `source lab_env/bin/activate` sets."""
    return {"VIRTUAL_ENV": str(env), "PATH": f"{env / 'bin'}{os.pathsep}{os.environ.get('PATH', '')}"}


def _sandbox(directory: Path, folder: str) -> Path:
    """A copy of the files of `folder` (not its subfolders, never .env)."""
    root = Path(tempfile.mkdtemp(prefix="ftorture-codex-"))
    (root / folder).mkdir()
    for path in (directory / folder).iterdir():
        if path.is_file() and path.name != ".env":
            shutil.copy2(path, root / folder / path.name)
    return root


def _with_sandbox(folder: str, body):
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        root = _sandbox(directory, folder)
        try:
            return body(ctx, root, timeout)
        finally:
            shutil.rmtree(root, ignore_errors=True)
    return runner


# ---- ex0 · construct.py ----------------------------------------------------
def _construct_outside(ctx: Context, root: Path, timeout: int) -> tuple[int, str, str, str]:
    python = _global_python()
    status, out, err = _run(ctx, root, ["ex0/construct.py"], timeout, python=python, drop=("VIRTUAL_ENV",))
    return status, out, err, python


def _outside(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    status, out, err, python = _construct_outside(ctx, root, timeout)
    shown = "python3 ex0/construct.py  (global interpreter)"
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = _missing(out, ("-m venv", "activate"))
    if python not in out and os.path.realpath(python) not in out and sys.base_prefix not in out:
        problems.append(f"the current Python ({python}) is not shown")
    if "lab_env" in out and "-m venv" not in out:
        problems.append("claims to be inside a virtual environment")
    return _outcome(problems, shown, out)


def _inside_venv(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    env, error = _lab(ctx)
    if env is None:
        return PyOutcome(True, f"python3 -m venv failed here ({error}): not tested")
    shown = f"(lab_env) python3 ex0/construct.py  ({env})"
    status, out, err = _run(ctx, root, ["ex0/construct.py"], timeout, python=str(env / "bin/python"),
                            env=_inside(env))
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = []
    # the name and the path of the venv on their own, not only inside the
    # path of the interpreter (which an "outside" message would show too)
    if not re.search(r"(?<![\w/\\.-])lab_env(?![\w/\\.-])", out):
        problems.append("the virtual environment's name (lab_env) is not shown")
    if not re.search(re.escape(str(env)) + r"(?![\w/\\.-])", out):
        problems.append(f"the environment path ({env}) is not shown")
    if "-m venv" in out:
        problems.append("still gives the instructions to create a virtual environment")
    if not any(str(env) in line and "site-packages" in line for line in out.splitlines()):
        problems.append("the venv's site-packages path is not shown")
    outside = _construct_outside(ctx, root, timeout)[1]
    if out.strip() == outside.strip():
        problems.append("same output inside and outside the virtual environment")
    return _outcome(problems, shown, out)


def _construct_wording(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    out = _construct_outside(ctx, root, timeout)[1]
    problems = _missing(out, ("LABORATORY STATUS: You are working in the open", "Virtual Environment: None detected"))
    env, _ = _lab(ctx)
    if env is not None:
        inside = _run(ctx, root, ["ex0/construct.py"], timeout, python=str(env / "bin/python"), env=_inside(env))[1]
        problems += _missing(inside, ("LABORATORY STATUS: The laboratory is sealed", "Virtual Environment: lab_env",
                                      f"Environment Path: {env}"))
    return _outcome(problems, "python3 ex0/construct.py (outside, then inside lab_env)", out)


# ---- ex0 · loading.py ------------------------------------------------------
def _requirement_names(text: str) -> list[str]:
    names = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = re.match(r"[A-Za-z0-9][A-Za-z0-9._-]*", line)
        if match:
            names.append(match.group(0))
    return names


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _pyproject_names(text: str) -> tuple[list[str] | None, str]:
    """Dependencies of pyproject.toml (Poetry's table or PEP 621), or (None, why)."""
    try:
        import tomllib
    except ImportError:                       # Python 3.10: a light reading
        names = re.findall(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*=", text.split("[tool.poetry.dependencies]", 1)[-1]
                           .split("\n[", 1)[0], re.M) if "[tool.poetry.dependencies]" in text else []
        return [n for n in names if n.lower() != "python"], ""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        return None, f"pyproject.toml is not valid TOML: {exc}"
    names = [name for name in data.get("tool", {}).get("poetry", {}).get("dependencies", {})
             if name.lower() != "python"]
    names += _requirement_names("\n".join(data.get("project", {}).get("dependencies", [])))
    groups = data.get("tool", {}).get("poetry", {}).get("group", {})
    for group in groups.values():
        names += [name for name in group.get("dependencies", {}) if name.lower() != "python"]
    return names, ""


def _reagents(root: Path) -> list[str]:
    try:
        return _requirement_names((root / "ex0/requirements.txt").read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        return []


def _declared(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    problems = []
    try:
        req = _requirement_names((root / "ex0/requirements.txt").read_text(encoding="utf-8"))
        toml_names, why = _pyproject_names((root / "ex0/pyproject.toml").read_text(encoding="utf-8"))
        source = (root / "ex0/loading.py").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return PyOutcome(False, str(exc))
    if not req:
        problems.append("requirements.txt declares no reagent")
    if toml_names is None:
        problems.append(why)
    elif not toml_names:
        problems.append("pyproject.toml declares no dependency ([tool.poetry.dependencies] or [project])")
    elif {_norm(n) for n in req} != {_norm(n) for n in toml_names}:
        problems.append(f"requirements.txt {sorted(req)} and pyproject.toml {sorted(toml_names)} "
                        "do not declare the same reagents")
    for name in req:
        module = {"python-dotenv": "dotenv", "scikit-learn": "sklearn"}.get(_norm(name), name.replace("-", "_"))
        if module not in source and name not in source:
            problems.append(f"loading.py never checks the declared reagent {name}")
    return _outcome(problems, "ex0/requirements.txt · ex0/pyproject.toml · ex0/loading.py")


def _loading_missing(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    env, error = _lab(ctx)
    if env is None:
        return PyOutcome(True, f"python3 -m venv failed here ({error}): not tested")
    shown = "python3 ex0/loading.py  (empty lab_env: no reagent installed)"
    status, out, err = _run(ctx, root, ["ex0/loading.py"], timeout, python=str(env / "bin/python"), env=_inside(env))
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = _missing(out, ("pip install", "poetry"))
    problems += [f"the missing reagent {name} is not named" for name in _reagents(root)
                 if name.lower() not in out.lower()]
    return _outcome(problems, shown, out)


def _versions(ctx: Context, names: list[str]) -> tuple[str, dict[str, str]] | None:
    """An interpreter of this machine with every declared reagent, and their versions."""
    probe = ("import importlib, json, sys\nout = {}\nfor name in sys.argv[1:]:\n"
             "    m = importlib.import_module(name)\n    out[name] = str(getattr(m, '__version__', ''))\n"
             "print(json.dumps(out))")
    seen = set()
    for python in (sys.executable, _global_python(), shutil.which("python3") or ""):
        if not python or os.path.realpath(python) in seen:
            continue
        seen.add(os.path.realpath(python))
        result = subprocess.run([python, "-c", probe, *names], capture_output=True, text=True, check=False,
                                timeout=60)
        if result.returncode == 0:
            try:
                return python, json.loads(result.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                continue
    return None


def _loading_installed(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    names = _reagents(root)
    modules = [{"python-dotenv": "dotenv", "scikit-learn": "sklearn"}.get(_norm(n), n.replace("-", "_"))
               for n in names]
    found = _versions(ctx, modules) if modules else None
    if not found:
        return PyOutcome(True, "the declared reagents are not installed on this machine: not tested")
    python, versions = found
    shown = f"python3 ex0/loading.py  ({python}, reagents installed)"
    status, out, err = _run(ctx, root, ["ex0/loading.py"], max(timeout, 30), python=python, drop=("VIRTUAL_ENV",))
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = [f"version of {name} ({version}) not shown" for name, version in versions.items()
                if version and version not in out]
    problems += _missing(out, ("pip", "poetry"))
    return _outcome(problems, shown, out)


def _loading_wording(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    env, _ = _lab(ctx)
    python = str(env / "bin/python") if env else sys.executable
    out = _run(ctx, root, ["ex0/loading.py"], timeout, python=python, env=_inside(env) if env else None)[1]
    return _outcome(_missing(out, ("REAGENT STATUS: Loading reagents...", "Checking dependencies:",
                                   "pip vs Poetry:")), "python3 ex0/loading.py", out)


# ---- ex1 · oracle.py -------------------------------------------------------
DOTENV_STANDIN = '''"""Stand-in for python-dotenv (not installed where ftorture runs)."""
import os
import sys


def find_dotenv(filename=".env", raise_error_if_not_found=False, usecwd=False):
    frame = sys._getframe(1)
    while frame and frame.f_code.co_filename == __file__:
        frame = frame.f_back
    start = os.getcwd() if usecwd or frame is None else os.path.dirname(os.path.abspath(frame.f_code.co_filename))
    while True:
        candidate = os.path.join(start, filename)
        if os.path.isfile(candidate):
            return candidate
        parent = os.path.dirname(start)
        if parent == start:
            return ""
        start = parent


def dotenv_values(dotenv_path=None, stream=None, verbose=False, interpolate=True, encoding="utf-8"):
    values = {}
    if stream is not None:
        text = stream.read()
    else:
        path = dotenv_path or find_dotenv()
        if not path or not os.path.isfile(path):
            return values
        with open(path, encoding=encoding) as handle:
            text = handle.read()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.replace("export ", "", 1).strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\\"'":
            value = value[1:-1]
        values[key] = value
    return values


def load_dotenv(dotenv_path=None, stream=None, verbose=False, override=False, interpolate=True,
                encoding="utf-8"):
    if dotenv_path is None and stream is None:
        dotenv_path = find_dotenv()
        if not dotenv_path:
            return False
    elif dotenv_path is not None and not os.path.isfile(dotenv_path):
        return False
    values = dotenv_values(dotenv_path, stream, encoding=encoding)
    for key, value in values.items():
        if override or key not in os.environ:
            os.environ[key] = value
    return bool(values)
'''

ENV_FILE = {"MATRIX_MODE": "development", "DATABASE_URL": "postgresql://ftorture:s3cr3t-pw@localhost:5432/lab",
            "API_KEY": "ftorture-secret-7d3f9a", "LOG_LEVEL": "CRITICAL",
            "ZION_ENDPOINT": "https://zion.ftorture.test"}


def _has_dotenv(python: str) -> bool:
    return subprocess.run([python, "-c", "import dotenv"], capture_output=True, check=False).returncode == 0


def _oracle(ctx: Context, root: Path, timeout: int, *, env_file: dict[str, str] | None,
            env: dict[str, str] | None = None) -> tuple[int, str, str, str]:
    """python3 ex1/oracle.py from the copy, with our .env (or none)."""
    dotenv = root / "ex1/.env"
    dotenv.unlink(missing_ok=True)
    if env_file is not None:
        dotenv.write_text("".join(f"{k}={v}\n" for k, v in env_file.items()), encoding="utf-8")
    extra = dict(env or {})
    if not _has_dotenv(sys.executable):
        site = root / ".ftorture-site"
        (site / "dotenv").mkdir(parents=True, exist_ok=True)
        (site / "dotenv/__init__.py").write_text(DOTENV_STANDIN, encoding="utf-8")
        extra["PYTHONPATH"] = str(site)
    drop = tuple(name for name in CONFIG if name not in extra) + ("VIRTUAL_ENV",)
    run_env = {**extra}
    status, out, err = run_python_subprocess(ctx, [sys.executable, "ex1/oracle.py"], cwd=root, timeout=timeout,
                                             extra_env=run_env, drop_env=drop)
    shown = "python3 ex1/oracle.py" + (" (with ex1/.env)" if env_file else " (no .env, no variable)")
    if env:
        shown = " ".join(f"{k}={v}" for k, v in env.items()) + " " + shown
    return status, out, err, shown


def _oracle_nothing(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    status, out, err, shown = _oracle(ctx, root, timeout, env_file=None)
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    words = ("missing", "warning", "not set", "default", "not found", "no .env", "not configured")
    problems = [] if any(word in out.lower() for word in words) else ["no warning about the missing configuration"]
    return _outcome(problems, shown, out)


def _oracle_dotenv(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    status, out, err, shown = _oracle(ctx, root, timeout, env_file=ENV_FILE)
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = []
    if "CRITICAL" not in out:
        problems.append("LOG_LEVEL=CRITICAL from .env is not shown: is the .env file loaded?")
    if "development" not in out.lower():
        problems.append("MATRIX_MODE=development not shown")
    if out.strip() == _oracle(ctx, root, timeout, env_file=None)[1].strip():
        problems.append("same output with and without .env")
    return _outcome(problems, shown + "  .env: LOG_LEVEL=CRITICAL, MATRIX_MODE=development", out)


def _oracle_override(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    env = {"MATRIX_MODE": "production", "LOG_LEVEL": "ERROR"}
    status, out, err, shown = _oracle(ctx, root, timeout, env_file=ENV_FILE, env=env)
    crash = _crash(status, out, err, shown, timeout)
    if crash:
        return crash
    problems = []
    if "production" not in out.lower():
        problems.append("MATRIX_MODE=production from the environment is not used")
    if "CRITICAL" in out or "ERROR" not in out:
        problems.append("LOG_LEVEL: the .env value (CRITICAL) wins over the environment (ERROR)")
    return _outcome(problems, shown + "  .env: LOG_LEVEL=CRITICAL, MATRIX_MODE=development", out)


def _oracle_modes(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    dev = _oracle(ctx, root, timeout, env_file=ENV_FILE)[1]
    prod = _oracle(ctx, root, timeout, env_file=ENV_FILE, env={"MATRIX_MODE": "production"})[1]

    def strip(text: str) -> str:
        return re.sub(r"\b(development|production|dev|prod)\b", "", text, flags=re.I)
    problems = [] if strip(dev) != strip(prod) else [
        "development and production only differ by the mode's name: show the difference"]
    return _outcome(problems, "MATRIX_MODE=development, then production", prod)


def _oracle_secret(ctx: Context, root: Path, timeout: int) -> PyOutcome:
    out = _oracle(ctx, root, timeout, env_file=ENV_FILE)[1]
    leaked = [name for name, value in (("API_KEY", ENV_FILE["API_KEY"]), ("DATABASE_URL password", "s3cr3t-pw"))
              if value in out]
    return _outcome([f"{name} printed in clear" for name in leaked], "python3 ex1/oracle.py (with ex1/.env)", out)


def _gitignored(text: str) -> bool:
    import fnmatch
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "!")):
            continue
        pattern = line.rstrip("/").removeprefix("**/").lstrip("/")
        if fnmatch.fnmatch(".env", pattern):
            return True
    return False


def _oracle_files(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    problems = []
    ex1 = directory / "ex1"
    read = {}
    for name in (".gitignore", ".env.example", "requirements.txt", "oracle.py"):
        try:
            read[name] = (ex1 / name).read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            problems.append(f"ex1/{name} unreadable")
            read[name] = ""
    if read[".gitignore"] and not _gitignored(read[".gitignore"]):
        problems.append("ex1/.gitignore does not ignore .env")
    keys = {line.split("=", 1)[0].replace("export ", "").strip() for line in read[".env.example"].splitlines()
            if "=" in line and not line.strip().startswith("#")}
    absent = [name for name in CONFIG if name not in keys]
    if read[".env.example"] and absent:
        problems.append(".env.example lacks " + ", ".join(absent))
    if read["requirements.txt"] and "python-dotenv" not in [_norm(n) for n in _requirement_names(
            read["requirements.txt"])]:
        problems.append("requirements.txt does not declare python-dotenv")
    try:
        tree = ast.parse(read["oracle.py"])
    except SyntaxError as exc:
        return PyOutcome(False, f"oracle.py: {exc}")
    uses = any((isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "dotenv")
               or (isinstance(n, ast.Import) and any(a.name.split(".")[0] == "dotenv" for a in n.names))
               for n in ast.walk(tree))
    if not uses:
        problems.append("oracle.py does not use python-dotenv (import dotenv)")
    example = {line.split("=", 1)[0].strip(): line.split("=", 1)[1].strip().strip("'\"")
               for line in read[".env.example"].splitlines() if "=" in line and not line.strip().startswith("#")}
    secret = example.get("API_KEY", "")
    literals = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    if len(secret) >= 6 and secret in literals:
        problems.append("the API_KEY of .env.example is written in oracle.py (hardcoded secret)")
    return _outcome(problems, "ex1/.gitignore · ex1/.env.example · ex1/requirements.txt · ex1/oracle.py")


# ---- ex2-ex4 · the package tree ---------------------------------------------
def _probe(code: str, desc: str):
    """Run `code` from the root (a fresh interpreter: `import alchemy` as a
    script of the root would); it calls done(problems)."""
    harness = ("import json, sys, io, contextlib, importlib\n"
               "def done(problems, **extra):\n"
               "    print(json.dumps({'ok': not problems, 'detail': '; '.join(problems[:3]), **extra}, default=repr))\n"
               "    raise SystemExit(0)\n"
               "def attempt(fn, *args):\n"
               "    out = io.StringIO()\n"
               "    try:\n"
               "        with contextlib.redirect_stdout(out):\n"
               "            return 'ok', fn(*args)\n"
               "    except BaseException as exc:\n"
               "        return type(exc).__name__, str(exc)\n"
               "def load(name):\n"
               "    state, value = attempt(importlib.import_module, name)\n"
               "    if state != 'ok':\n"
               "        done([f'import {name} failed: {state}: {value}'])\n"
               "    return value\n"
               "def same(label, state, got, want):\n"
               "    if state != 'ok':\n"
               "        return [f'{label} raised {state}: {got}']\n"
               "    return [] if got == want else [f'{label} returned {got!r}, expected {want!r}']\n")

    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        status, stdout, stderr = _run(ctx, directory, ["-c", harness + code], timeout)
        if status == 124:
            return PyOutcome(False, f"timeout ({timeout}s)", input_desc=desc, timed_out=True)
        lines = [line for line in stdout.splitlines() if line.strip()]
        try:
            payload = json.loads(lines[-1])
        except (IndexError, ValueError):
            err = (stderr.strip() or stdout.strip()).splitlines()
            return PyOutcome(False, err[-1] if err else f"exit {status}", input_desc=desc,
                             actual="\n".join(err[-4:]))
        return PyOutcome(bool(payload.get("ok")), str(payload.get("detail", "")), input_desc=desc)
    return runner


ELEMENTS = f"""
problems = []
root = load('elements')
inner = load('alchemy.elements')
for mod, name, want in ((root, 'create_fire', {FIRE!r}), (root, 'create_water', {WATER!r}),
                        (inner, 'create_earth', {EARTH!r}), (inner, 'create_air', {AIR!r})):
    where = 'elements.py' if mod is root else 'alchemy/elements.py'
    fn = getattr(mod, name, None)
    if not callable(fn):
        problems.append(f'{{where}}: missing {{name}}()')
        continue
    problems += same(f'{{name}}()', *attempt(fn), want)
done(problems)
"""

INTERFACE = f"""
problems = []
alchemy = load('alchemy')
air = getattr(alchemy, 'create_air', None)
if not callable(air):
    problems.append('import alchemy: alchemy.create_air is not exposed by alchemy/__init__.py')
else:
    problems += same('alchemy.create_air()', *attempt(air), {AIR!r})
if hasattr(alchemy, 'create_earth'):
    problems.append('alchemy.create_earth is reachable through import alchemy: __init__.py must not expose it')
done(problems)
"""

POTIONS = f"""
potions = load('alchemy.potions')
problems = []
for name, want in (('healing_potion', {HEALING!r}), ('strength_potion', {STRENGTH!r})):
    fn = getattr(potions, name, None)
    if not callable(fn):
        problems.append(f'alchemy/potions.py: missing {{name}}()')
    else:
        problems += same(f'{{name}}()', *attempt(fn), want)
done(problems)
"""

GOLD_CODE = f"""
recipes = load('alchemy.transmutation.recipes')
fn = getattr(recipes, 'lead_to_gold', None)
if not callable(fn):
    done(['alchemy/transmutation/recipes.py: missing lead_to_gold()'])
done(same('lead_to_gold()', *attempt(fn), {GOLD!r}))
"""

LIGHT = """
book = load('alchemy.grimoire.light_spellbook')
check = load('alchemy.grimoire.light_validator')
problems = []
allowed = getattr(book, 'light_spell_allowed_ingredients', None)
validate = getattr(check, 'validate_ingredients', None)
record = getattr(book, 'light_spell_record', None)
for name, fn in (('light_spell_allowed_ingredients', allowed), ('validate_ingredients', validate),
                 ('light_spell_record', record)):
    if not callable(fn):
        done([f'missing {name}()'])
problems += same('light_spell_allowed_ingredients()', *attempt(allowed), ['earth', 'air', 'fire', 'water'])
for text, valid in (('Earth, wind and fire', True), ('pure WATER', True), ('AiR', True),
                    ('sand and stone', False), ('', False)):
    state, value = attempt(validate, text)
    if state != 'ok':
        problems.append(f'validate_ingredients({text!r}) raised {state}: {value}')
    elif not isinstance(value, str) or text not in value:
        problems.append(f'validate_ingredients({text!r}) returned {value!r}: the ingredients are not in it')
    elif valid and ('INVALID' in value or 'VALID' not in value):
        problems.append(f'validate_ingredients({text!r}) returned {value!r}: VALID expected (case insensitive)')
    elif not valid and 'INVALID' not in value:
        problems.append(f'validate_ingredients({text!r}) returned {value!r}: INVALID expected')
state, value = attempt(record, 'Fantasy', 'Earth, wind and fire')
if state != 'ok':
    problems.append(f"light_spell_record('Fantasy', 'Earth, wind and fire') raised {state}: {value}")
elif not isinstance(value, str) or 'Fantasy' not in value or 'INVALID' in value or 'VALID' not in value:
    problems.append(f"light_spell_record('Fantasy', 'Earth, wind and fire') returned {value!r}: recorded expected")
state, value = attempt(record, 'Doom', 'sand and stone')
if state == 'ok' and isinstance(value, str) and 'INVALID' not in value and 'reject' not in value.lower():
    problems.append(f"light_spell_record('Doom', 'sand and stone') returned {value!r}: rejected expected")
done(problems)
"""


def _light_order(first: str):
    return _probe(f"""
load({first!r})
book = load('alchemy.grimoire.light_spellbook')
state, value = attempt(getattr(book, 'light_spell_record', lambda *a: None), 'Fantasy', 'fire')
done([] if state == 'ok' else [f'light_spell_record() raised {{state}}: {{value}} after importing {first} first'])
""", f"import {first} first")


def _light_orders(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    for first in ("alchemy.grimoire", "alchemy.grimoire.light_validator", "alchemy.grimoire.light_spellbook"):
        outcome = _light_order(first)(ctx, directory, timeout)
        if not outcome.ok:
            return outcome
    return PyOutcome(True)


DARK = """
state, value = attempt(importlib.import_module, 'alchemy.grimoire.dark_spellbook')
if state == 'ok':
    done(['importing alchemy.grimoire.dark_spellbook works: the dark pair must explode on its circular import'])
if state != 'ImportError' or ('circular' not in value and 'partially initialized' not in value):
    done([f'import failed with {state}: {value} (a circular ImportError is expected)'])
done([])
"""


def _top_imports(tree: ast.Module) -> set[str]:
    """Modules imported at the top level of a file (relative ones as '.name')."""
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            names |= {alias.name.rsplit(".", 1)[-1] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            names.add((node.module or "").rsplit(".", 1)[-1])
            names |= {alias.name for alias in node.names}
    return names


def _dark_design(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    problems = []
    trees = {}
    for name in ("dark_spellbook", "dark_validator"):
        try:
            trees[name] = ast.parse((directory / f"alchemy/grimoire/{name}.py").read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError) as exc:
            return PyOutcome(False, f"{name}.py: {exc}")
    for name, other in (("dark_spellbook", "dark_validator"), ("dark_validator", "dark_spellbook")):
        if other not in _top_imports(trees[name]):
            problems.append(f"{name}.py does not import {other} at its top (the naive cycle)")
    functions = {name: {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
                 for name, tree in trees.items()}
    for name, function in (("dark_spellbook", "dark_spell_allowed_ingredients"),
                           ("dark_spellbook", "dark_spell_record"), ("dark_validator", "validate_ingredients")):
        if function not in functions[name]:
            problems.append(f"{name}.py: missing {function}()")
    words = {n.value.lower() for n in ast.walk(trees["dark_spellbook"])
             if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    absent = [w for w in ("bats", "frogs", "arsenic", "eyeball") if w not in words]
    if absent:
        problems.append("dark ingredients missing: " + ", ".join(absent))
    return _outcome(problems, "alchemy/grimoire/dark_spellbook.py · dark_validator.py")


def _recipes_imports(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    try:
        tree = ast.parse((directory / "alchemy/transmutation/recipes.py").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, SyntaxError) as exc:
        return PyOutcome(False, str(exc))
    imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    relative = any(isinstance(n, ast.ImportFrom) and n.level for n in imports)
    absolute = any(isinstance(n, ast.Import) or not n.level for n in imports)
    problems = ([] if relative else ["no relative import (from .. import ...)"]) + \
               ([] if absolute else ["no absolute import (from alchemy... / import elements)"])
    return _outcome(problems, "alchemy/transmutation/recipes.py")


def _uses(tree: ast.Module, *, module: str = "", imported: str = "") -> bool:
    for node in ast.walk(tree):
        if imported and isinstance(node, ast.Import) and any(a.name == imported for a in node.names):
            return True
        if module and isinstance(node, ast.ImportFrom) and not node.level and node.module == module:
            return True
    return False


def _script(rel: str, check, *, how: dict[str, str] | None = None):
    """python3 <rel> from the root; check(status, stdout, stderr) -> problems.
    `how`: the import structure the subject asks for ({'imported': 'x'} or
    {'module': 'x'})."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        shown = f"python3 {rel}"
        problems = []
        if how:
            try:
                tree = ast.parse((directory / rel).read_text(encoding="utf-8"))
            except (OSError, UnicodeError, SyntaxError) as exc:
                return PyOutcome(False, str(exc), input_desc=shown)
            if not _uses(tree, **how):
                form = f"import {how['imported']}" if "imported" in how else f"from {how['module']} import ..."
                problems.append(f"{rel} does not use {form}")
        status, out, err = _run(ctx, directory, [rel], timeout)
        if status == 124:
            return PyOutcome(False, f"timeout ({timeout}s)", input_desc=shown, timed_out=True)
        problems += check(status, out, err)
        return _outcome(problems, shown, out + ("\n" + err.strip()[-300:] if err.strip() else ""))
    return runner


def _clean(*needles: str):
    def check(status: int, out: str, err: str) -> list[str]:
        if status != 0 or "Traceback" in err:
            return [f"crashed: {(err.strip().splitlines() or [f'exit {status}'])[-1]}"]
        return [f"{needle!r} not printed" for needle in needles if needle not in out]
    return check


def _alembic_1(status: int, out: str, err: str) -> list[str]:
    problems = [] if AIR in out else [f"{AIR!r} not printed"]
    if EARTH in out:
        problems.append("create_earth() was reached through import alchemy")
    raised = status != 0 and "AttributeError" in err
    caught = status == 0 and any(word in out for word in ("AttributeError", "has no attribute"))
    if not raised and not caught:
        problems.append("calling alchemy.create_earth() must fail with an AttributeError (raised or caught "
                        "and shown)")
    return problems


def _kaboom_1(status: int, out: str, err: str) -> list[str]:
    text = err if status != 0 else out
    if "circular" in text or "partially initialized" in text:
        return []
    if status == 0:
        return ["no exception: importing dark_spellbook must explode on the circular import"]
    return [f"failed, but not on a circular import: {(err.strip().splitlines() or ['?'])[-1]}"]


def _kaboom_0(status: int, out: str, err: str) -> list[str]:
    problems = _clean()(status, out, err)
    if not problems and ("- VALID" not in out or "INVALID" in out):
        problems.append("no valid light spell recorded")
    return problems


EXAMPLES = {
    "ft_alembic_0.py": "=== Alembic 0 ===\nUsing: 'import ...' structure to access elements.py\n"
                       f"Testing create_fire: {FIRE}",
    "ft_alembic_1.py": "=== Alembic 1 ===\nAccessing the alchemy module using 'import alchemy'\n"
                       f"Testing create_air: {AIR}\nNow show that not all functions can be reached\n"
                       "This will raise an exception!\nTesting the hidden create_earth:",
    "ft_distillation_0.py": "=== Distillation 0 ===\nDirect access to alchemy/potions.py\n"
                            f"Testing strength_potion: {STRENGTH}\nTesting healing_potion: {HEALING}",
    "ft_transmutation_0.py": "=== Transmutation 0 ===\nUsing file alchemy/transmutation/recipes.py directly\n"
                             f"Testing lead to gold: {GOLD}",
    "ft_kaboom_0.py": "=== Kaboom 0 ===\nUsing grimoire module directly\n"
                      "Testing record light spell: Spell recorded: Fantasy (Earth, wind and fire - VALID)",
    "ft_kaboom_1.py": "=== Kaboom 1 ===\nAccess to alchemy/grimoire/dark_spellbook.py directly\n"
                      "Test import now - THIS WILL RAISE AN UNCAUGHT EXCEPTION",
}


def _wording(*scripts: str):
    """The subject's example output, line by line (the lines before the
    traceback for the scripts that fail on purpose)."""
    def runner(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
        for rel in scripts:
            out = _run(ctx, directory, [rel], timeout)[1]
            got = [line.rstrip() for line in out.strip().splitlines()]
            want = EXAMPLES[rel].splitlines()
            for index, line in enumerate(want):
                have = got[index] if index < len(got) else "(nothing)"
                if have != line and not (index == len(want) - 1 and have.startswith(line)):
                    return PyOutcome(False, f"{rel} line {index + 1}: {have!r}, subject: {line!r}",
                                     input_desc=f"python3 {rel}", actual=out.strip()[-400:])
        return PyOutcome(True)
    return runner


def _no_sys_path(ctx: Context, directory: Path, timeout: int) -> PyOutcome:
    """"It is forbidden to modify sys.path anywhere in this project"."""
    from ..subject.common import project_files
    problems = []
    for path in project_files(directory, ignore_hidden=ctx.options.ignore_hidden):
        if path.suffix != ".py" or not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, SyntaxError):
            continue
        rel = path.relative_to(directory).as_posix()
        for node in ast.walk(tree):
            target = node.func.value if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) else None
            stores = [t for t in getattr(node, "targets", [getattr(node, "target", None)]) if t is not None] \
                if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)) else []
            for candidate in ([target] if target is not None else []) + \
                    [t.value if isinstance(t, ast.Subscript) else t for t in stores]:
                if isinstance(candidate, ast.Attribute) and candidate.attr == "path" \
                        and isinstance(candidate.value, ast.Name) and candidate.value.id == "sys":
                    problems.append(f"{rel}:{node.lineno} modifies sys.path")
    return _outcome(problems, "every .py of the project")


SUITES: tuple[PySuite, ...] = (
    PySuite("ex0", "ex0 · sealed laboratory", ("ex0/construct.py", "ex0/loading.py", "ex0/requirements.txt",
                                               "ex0/pyproject.toml"), aliases=("0", "construct", "loading"), cases=(
        PyTestCase("construct: outside a venv", "construct : hors d'un venv", _with_sandbox("ex0", _outside)),
        PyTestCase("construct: inside a venv", "construct : dans un venv", _with_sandbox("ex0", _inside_venv)),
        PyTestCase("reagents declared for pip and Poetry", "réactifs déclarés pour pip et Poetry", _declared),
        PyTestCase("loading: reagents missing, no crash", "loading : réactifs absents, pas de crash",
                   _with_sandbox("ex0", _loading_missing)),
        PyTestCase("loading: versions installed", "loading : versions installées",
                   _with_sandbox("ex0", _loading_installed), timeout=60),
        PyTestCase("output as in the subject", "sortie comme le sujet",
                   _with_sandbox("ex0", lambda c, r, t: _join(_construct_wording(c, r, t), _loading_wording(c, r, t))),
                   speculative=True),
    )),
    PySuite("ex1", "ex1 · oracle", ("ex1/oracle.py", "ex1/requirements.txt", "ex1/.env.example", "ex1/.gitignore"),
            aliases=("1", "oracle"), cases=(
        PyTestCase(".gitignore, .env.example, dotenv", ".gitignore, .env.example, dotenv", _oracle_files),
        PyTestCase("no configuration: warns, no crash", "sans configuration : avertit, pas de crash",
                   _with_sandbox("ex1", _oracle_nothing)),
        PyTestCase(".env file loaded", "fichier .env chargé", _with_sandbox("ex1", _oracle_dotenv)),
        PyTestCase("environment wins over .env", "l'environnement l'emporte sur .env",
                   _with_sandbox("ex1", _oracle_override)),
        PyTestCase("development vs production visible", "développement / production visibles",
                   _with_sandbox("ex1", _oracle_modes), speculative=True),
        PyTestCase("secrets not printed", "secrets non affichés", _with_sandbox("ex1", _oracle_secret),
                   speculative=True),
    )),
    PySuite("ex2", "ex2 · alembic", SPECS[2].relative_files, aliases=("2", "alembic"), cases=(
        PyTestCase("the four elements", "les quatre éléments", _probe(ELEMENTS, "create_fire/water/earth/air()")),
        PyTestCase("__init__.py exposes create_air only", "__init__.py n'expose que create_air",
                   _probe(INTERFACE, "import alchemy")),
        PyTestCase("ft_alembic_0.py", "ft_alembic_0.py",
                   _script("ft_alembic_0.py", _clean(FIRE), how={"imported": "elements"})),
        PyTestCase("ft_alembic_1.py: create_earth fails", "ft_alembic_1.py : create_earth échoue",
                   _script("ft_alembic_1.py", _alembic_1, how={"imported": "alchemy"})),
        PyTestCase("sys.path never modified", "sys.path jamais modifié", _no_sys_path),
        PyTestCase("output as in the subject", "sortie comme le sujet",
                   _wording("ft_alembic_0.py", "ft_alembic_1.py"), speculative=True),
    )),
    PySuite("ex3", "ex3 · transmutation", SPECS[3].relative_files, aliases=("3", "distillation", "transmutation"),
            cases=(
        PyTestCase("potions", "potions", _probe(POTIONS, "healing_potion(), strength_potion()")),
        PyTestCase("lead_to_gold()", "lead_to_gold()", _probe(GOLD_CODE, "alchemy.transmutation.recipes")),
        PyTestCase("absolute and relative imports", "imports absolu et relatif", _recipes_imports),
        PyTestCase("ft_distillation_0.py", "ft_distillation_0.py",
                   _script("ft_distillation_0.py", _clean(STRENGTH, HEALING), how={"module": "alchemy.potions"})),
        PyTestCase("ft_transmutation_0.py", "ft_transmutation_0.py",
                   _script("ft_transmutation_0.py", _clean(GOLD),
                           how={"imported": "alchemy.transmutation.recipes"})),
        PyTestCase("output as in the subject", "sortie comme le sujet",
                   _wording("ft_distillation_0.py", "ft_transmutation_0.py"), speculative=True),
    )),
    PySuite("ex4", "ex4 · grimoire", SPECS[4].relative_files, aliases=("4", "grimoire", "kaboom"), cases=(
        PyTestCase("light spellbook and validator", "spellbook et validator light",
                   _probe(LIGHT, "light_spell_record(), validate_ingredients()")),
        PyTestCase("light pair: any import order", "paire light : tout ordre d'import", _light_orders),
        PyTestCase("dark pair explodes (circular import)", "la paire dark explose (import circulaire)",
                   _probe(DARK, "from alchemy.grimoire.dark_spellbook import dark_spell_record")),
        PyTestCase("dark pair: naive cycle at the top", "paire dark : cycle naïf en tête", _dark_design),
        PyTestCase("ft_kaboom_0.py", "ft_kaboom_0.py", _script("ft_kaboom_0.py", _kaboom_0)),
        PyTestCase("ft_kaboom_1.py explodes", "ft_kaboom_1.py explose", _script("ft_kaboom_1.py", _kaboom_1)),
        PyTestCase("output as in the subject", "sortie comme le sujet",
                   _wording("ft_kaboom_0.py", "ft_kaboom_1.py"), speculative=True),
    )),
)


def _join(*outcomes: PyOutcome) -> PyOutcome:
    for outcome in outcomes:
        if not outcome.ok:
            return outcome
    return PyOutcome(True)


# files only this subject has (python-module-06 also has ft_alembic_*.py,
# with more of them; The Matrix has ex0/construct.py too)
MARKERS = ("ex0/loading.py", "ex1/oracle.py", "ft_kaboom_1.py", "ft_alembic_1.py", "ft_transmutation_0.py")


class Py05bProject(PythonProject):
    def matches(self, directory: Path, *, ignore_hidden: bool = False) -> bool:
        return any((directory / rel).is_file() for rel in MARKERS) and not (directory / "ft_alembic_2.py").exists()


PROJECT = Py05bProject(key="py05b", name="python-module-05b", header="", subject="1.0",
                       aliases=("python05b", "python-module-05b", "codex", "the_codex"),
                       specs=SPECS, suites=SUITES, check_naming_conventions=True, default_timeout=10)
