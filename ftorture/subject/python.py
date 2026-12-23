"""Native subject checks for 42 Python modules: structure, flake8, mypy, AST."""
import ast
import builtins
from dataclasses import dataclass
from pathlib import Path
import re
import shutil

from ..checks import CheckSession
from ..runtime import Context
from .common import check_files, project_files

BUILTIN_NAMES = frozenset(dir(builtins))
# ValueError, ZeroDivisionError, Exception...: allowed where a subject says so
BUILTIN_EXCEPTIONS = frozenset(name for name in dir(builtins)
                               if isinstance(getattr(builtins, name), type)
                               and issubclass(getattr(builtins, name), BaseException))
TYPE_IMPORTS = frozenset({"typing", "__future__", "collections.abc"})
PASCAL_RE = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
SNAKE_RE = re.compile(r"^_?[a-z][a-z0-9_]*$")


@dataclass(frozen=True)
class ExerciseSpec:
    key: str
    directory: str
    files: tuple[str, ...]
    authorized: frozenset[str] = frozenset()
    allow_helpers: bool = False
    allow_classes: bool = False
    allow_main_block: bool = False
    require_main_block: bool = False
    require_type_hints: bool = False
    allowed_imports: frozenset[str] = frozenset()
    expected_functions: tuple[str, ...] = ()
    expected_classes: tuple[str, ...] = ()
    # mypy error codes the subject asks to keep on purpose (py02 ex2: the
    # deliberate "abc" + 1 that raises TypeError gives an [operator] error)
    mypy_expected: frozenset[str] = frozenset()
    # package folders (py05 ex3/, ex4/): every file inside belongs to the
    # exercise ("all the files needed by the exercise"), its .py are checked
    packages: tuple[str, ...] = ()
    # import the project's own modules / packages (and relative imports)
    allow_local_imports: bool = False

    @property
    def relative_files(self) -> tuple[str, ...]:
        return tuple(f"{self.directory}/{name}" if self.directory else name for name in self.files)


def exercise_files(spec: ExerciseSpec, root: Path, ignore_hidden: bool = False) -> tuple[str, ...]:
    """The exercise's files: the ones the subject names, then the other .py of
    its packages."""
    named = spec.relative_files
    if not spec.packages:
        return named
    extra = sorted(rel for path in project_files(root, ignore_hidden=ignore_hidden)
                   if path.suffix == ".py" and path.is_file()
                   and (rel := path.relative_to(root).as_posix()) not in named
                   and any(rel.startswith(package.rstrip("/") + "/") for package in spec.packages))
    return (*named, *extra)


def local_modules(root: Path) -> set[str]:
    """Module names the project itself provides (root .py files, packages)."""
    try:
        return {path.stem for path in root.iterdir() if path.suffix == ".py"} | {
            path.name for path in root.iterdir() if path.is_dir() and (path / "__init__.py").is_file()}
    except OSError:
        return set()


def is_main_guard(node: ast.AST) -> bool:
    if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
        return False
    test = node.test
    if len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq) or len(test.comparators) != 1:
        return False
    left, right = test.left, test.comparators[0]
    pairs = ((left, right), (right, left))
    return any(isinstance(a, ast.Name) and a.id == "__name__"
               and isinstance(b, ast.Constant) and b.value == "__main__"
               for a, b in pairs)


def is_docstring(node: ast.AST) -> bool:
    return (isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str))


def allowed_python_path(expected_files: set[str], relative: str) -> bool:
    path = Path(relative)
    return path.name == ".gitignore" or relative in expected_files


def check_expected_files(session: CheckSession, specs: tuple[ExerciseSpec, ...]) -> list[str]:
    root = session.ctx.options.directory
    expected = [rel for spec in specs for rel in spec.relative_files]
    present = [rel for rel in expected if (root / rel).is_file()]
    missing = [rel for rel in expected if not (root / rel).is_file()]
    session.check(
        "KO" if missing else "OK",
        "Required files", "Fichiers attendus",
        f"{len(present)}/{len(expected)} present" + (f" ({len(missing)} missing)" if missing else ""),
        f"{len(present)}/{len(expected)} présents" + (f" ({len(missing)} manquants)" if missing else ""),
    )
    session.details(missing)
    return present


def check_syntax(session: CheckSession, files: list[str]) -> dict[str, ast.Module]:
    root = session.ctx.options.directory
    trees: dict[str, ast.Module] = {}
    errors: list[str] = []
    for rel in files:
        try:
            source = (root / rel).read_text(encoding="utf-8")
            trees[rel] = ast.parse(source, filename=rel)
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append(f"{rel}: {exc}")
    session.check(
        "KO" if errors else "OK",
        "Python syntax", "Syntaxe Python",
        f"{len(errors)} syntax errors" if errors else f"{len(trees)} files parsed cleanly",
        f"{len(errors)} erreurs de syntaxe" if errors else f"{len(trees)} fichiers valides",
    )
    session.details(errors)
    return trees


def check_flake8(session: CheckSession, files: list[str]) -> None:
    if not session.ctx.options.norm:
        session.check("SKIP", "flake8", "flake8", "disabled (--no-norm)", "désactivé (--no-norm)")
        return
    if not shutil.which("flake8"):
        session.check("SKIP", "flake8", "flake8", "not installed (pip install flake8)",
                      "non installé (pip install flake8)")
        return
    if not files:
        session.check("SKIP", "flake8", "flake8", "no .py file", "aucun fichier .py")
        return
    status, output = session.capture(["flake8", *files], cwd=session.ctx.options.directory, name="flake8")
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    bad = bool(status or lines)
    session.check(
        "KO" if bad else "OK", "flake8", "flake8",
        f"{len(lines)} style issues; see checks/ logs" if bad else "no errors",
        f"{len(lines)} erreurs de style ; voir checks/" if bad else "aucune erreur",
        soft=True,
    )
    if bad:
        session.details(lines, 8)


def _mypy_errors(output: str, expected: dict[str, frozenset[str]]) -> list[str]:
    """mypy error lines, without the ones a subject asks to keep (by file + code)."""
    errors = []
    for line in output.splitlines():
        if ": error:" not in line:
            continue
        rel = line.split(":", 1)[0]
        code = line.rsplit("[", 1)[-1].rstrip("]").strip() if line.rstrip().endswith("]") else ""
        # mypy may print a file of a folder that is not a package by its bare name
        codes = expected.get(rel) or next((v for k, v in expected.items() if "/" not in rel
                                           and Path(k).name == rel), frozenset())
        if code and code in codes:
            continue
        errors.append(line.strip())
    return errors


def check_mypy(session: CheckSession, required_files: list[str], optional_files: list[str],
               expected: dict[str, frozenset[str]] | None = None) -> None:
    expected = expected or {}
    if not session.ctx.options.norm:
        session.check("SKIP", "mypy", "mypy", "disabled (--no-norm)", "désactivé (--no-norm)")
        return
    if not shutil.which("mypy"):
        session.check("SKIP", "mypy", "mypy", "not installed (pip install mypy)",
                      "non installé (pip install mypy)")
        return
    if not required_files and not optional_files:
        session.check("SKIP", "mypy", "mypy", "no .py file", "aucun fichier .py")
        return
    directory = session.ctx.options.directory
    # one cache per project folder: two folders with a module of the same name
    # (data_processor.py at the root, then in ex0/) made mypy report the
    # other folder's path, so an error the subject asks to keep was not matched
    import hashlib
    folder = hashlib.sha1(str(directory.resolve()).encode()).hexdigest()[:12]
    cache_dir = str(session.directory / "mypy_cache" / folder)
    if required_files:
        status, output = session.capture(
            ["mypy", "--strict", "--cache-dir", cache_dir, "--ignore-missing-imports", "--no-error-summary",
             *required_files],
            cwd=directory, name="mypy",
        )
        errors = _mypy_errors(output, expected)
        # mypy exits 1 for the expected errors too: only what is left counts
        bad = bool(errors) or (status not in (0, 1))
        session.check(
            "KO" if bad else "OK", "mypy --strict", "mypy --strict",
            f"{len(errors)} type errors; see checks/ logs" if bad else "no type error in strict mode",
            f"{len(errors)} erreurs de typage ; voir checks/" if bad else "aucune erreur de typage en mode strict",
            soft=True,
        )
        if bad:
            session.details(errors or output.splitlines(), 8)
    if optional_files:
        status, output = session.capture(
            ["mypy", "--strict", "--cache-dir", cache_dir, "--ignore-missing-imports", "--no-error-summary",
             *optional_files],
            cwd=directory, name="mypy-optional",
        )
        errors = _mypy_errors(output, expected)
        if errors or status not in (0, 1):
            session.check(
                "WARN", "mypy --strict (others)", "mypy --strict (autres)",
                f"{len(errors)} type errors in exercises where typing is not required",
                f"{len(errors)} erreurs de typage dans les exercices où le typage n'est pas imposé",
            )
            session.details(errors, 6)
        else:
            session.check("OK", "mypy --strict (others)", "mypy --strict (autres)",
                          "no type error in strict mode", "aucune erreur de typage en mode strict")


GENERICS = frozenset({"list", "dict", "set", "frozenset", "tuple", "type", "List", "Dict", "Set",
                      "FrozenSet", "Tuple", "Type", "Iterable", "Iterator", "Sequence", "Mapping",
                      "Callable", "Generator", "Optional", "Union"})


def annotation_issues(rel: str, tree: ast.Module) -> list[str]:
    """Every function (methods, nested ones too) needs typed parameters and a
    return type, and a generic type needs its parameters (list[int], not
    list), as mypy --strict asks; works even when mypy is not installed."""
    issues: list[str] = []

    def bare_generics(annotation: ast.expr | None) -> list[str]:
        names = []
        for node in ast.walk(annotation) if annotation is not None else ():
            if isinstance(node, (ast.Name, ast.Attribute)):
                name = node.id if isinstance(node, ast.Name) else node.attr
                parent_subscripted = any(isinstance(sub, ast.Subscript) and sub.value is node
                                         for sub in ast.walk(annotation))
                if name in GENERICS and not parent_subscripted:
                    names.append(name)
        return names
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
            if node.args.vararg:
                args.append(node.args.vararg)
            if node.args.kwarg:
                args.append(node.args.kwarg)
            untyped = [arg.arg for arg in args if arg.arg not in ("self", "cls") and arg.annotation is None]
            if untyped:
                issues.append(f"{rel}:{node.lineno} {node.name}() untyped param(s): {', '.join(untyped)}")
            if node.returns is None:
                issues.append(f"{rel}:{node.lineno} {node.name}() missing return type")
            for annotation in [arg.annotation for arg in args] + [node.returns]:
                for name in bare_generics(annotation):
                    issues.append(f"{rel}:{node.lineno} {node.name}(): {name} without its type "
                                  f"parameters ({name}[...])")
        elif isinstance(node, ast.AnnAssign):
            for name in bare_generics(node.annotation):
                issues.append(f"{rel}:{node.lineno} {name} without its type parameters ({name}[...])")
    return issues


def check_type_annotations(session: CheckSession, trees: dict[str, ast.Module],
                           required_files: list[str], optional_files: list[str] = ()) -> None:
    for files, required in ((required_files, True), (optional_files, False)):
        if not files:
            continue
        missing = [issue for rel in files if rel in trees for issue in annotation_issues(rel, trees[rel])]
        if required:
            session.check(
                "KO" if missing else "OK",
                "Type annotations", "Annotations de type",
                f"{len(missing)} missing annotations" if missing else "every function fully typed",
                f"{len(missing)} annotations manquantes" if missing else "toutes les fonctions entièrement typées",
                soft=True,
            )
        else:
            session.check(
                "WARN" if missing else "OK",
                "Type annotations (others)", "Annotations (autres)",
                f"{len(missing)} missing where typing is not required" if missing else "every function fully typed",
                f"{len(missing)} manquantes là où le typage n'est pas imposé" if missing
                else "toutes les fonctions entièrement typées",
            )
        session.details(missing, 8)


def check_top_level_policy(session: CheckSession, trees: dict[str, ast.Module],
                           specs: tuple[ExerciseSpec, ...]) -> None:
    issues: list[str] = []
    root = session.ctx.options.directory
    for spec in specs:
        for rel in exercise_files(spec, root, session.ctx.options.ignore_hidden):
            tree = trees.get(rel)
            if tree is None:
                continue
            has_main = False
            for node in tree.body:
                if is_docstring(node):
                    continue
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    continue
                if isinstance(node, ast.ClassDef) and spec.allow_classes:
                    continue
                if is_main_guard(node):
                    has_main = True
                    if not spec.allow_main_block:
                        issues.append(f"{rel}:{node.lineno} forbidden if __name__ == '__main__' block")
                    continue
                if not spec.allow_main_block:
                    issues.append(f"{rel}:{node.lineno} top-level {type(node).__name__} outside functions")
            if spec.require_main_block and not has_main and rel in spec.relative_files:
                issues.append(f"{rel}: missing if __name__ == '__main__' block")
    session.check(
        "KO" if issues else "OK",
        "Module structure", "Structure des modules",
        f"{len(issues)} structure violations" if issues else "clean module layout",
        f"{len(issues)} violations de structure" if issues else "structure conforme",
    )
    session.details(issues, 8)


def check_authorized(session: CheckSession, trees: dict[str, ast.Module],
                     specs: tuple[ExerciseSpec, ...]) -> None:
    issues: list[str] = []
    root = session.ctx.options.directory
    local = local_modules(root)
    for spec in specs:
        allowed_imports = spec.allowed_imports | TYPE_IMPORTS | (local if spec.allow_local_imports else set())
        for rel in exercise_files(spec, root, session.ctx.options.ignore_hidden):
            tree = trees.get(rel)
            if tree is None:
                continue
            defined: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    defined.add(node.name)
                elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                    defined.add(node.id)
                elif isinstance(node, ast.arg):
                    defined.add(node.arg)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        if alias.name not in allowed_imports and top not in allowed_imports:
                            issues.append(f"{rel}:{node.lineno} unauthorized import '{alias.name}'")
                elif isinstance(node, ast.ImportFrom):
                    if node.level and spec.allow_local_imports:
                        continue                 # from . import x: the package itself
                    mod = node.module or ""
                    top = mod.split(".", 1)[0]
                    if mod not in allowed_imports and top not in allowed_imports:
                        issues.append(f"{rel}:{node.lineno} unauthorized import from '{mod}'")
                elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    name = node.func.id
                    if name in BUILTIN_NAMES and name not in defined and name not in spec.authorized:
                        issues.append(f"{rel}:{node.lineno} unauthorized builtin '{name}()'")
    session.check(
        "KO" if issues else "OK",
        "Authorized functions", "Fonctions autorisées",
        f"{len(issues)} unauthorized calls/imports" if issues else "only authorized builtins/imports",
        f"{len(issues)} appels/imports non autorisés" if issues else "uniquement les fonctions autorisées",
    )
    session.details(issues, 8)


def uncalled_functions(rel: str, tree: ast.Module) -> list[str]:
    """A function, class or method printed instead of called: f"{test}",
    print(test), str(self.describe), "{}".format(test)... shows
    "<function test at 0x...>" and runs fine, so no test catches it."""
    stored = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)
              and isinstance(node.ctx, (ast.Store, ast.Del))}
    stored |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.arg)}
    stored |= {(alias.asname or alias.name).split(".")[0] for node in ast.walk(tree)
               if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names}
    callables = {node.name for node in ast.walk(tree)
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))} - stored
    methods: dict[int, set[str]] = {}            # id(class) -> its methods (not properties)
    for cls in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
        assigned = {target.attr for node in ast.walk(cls) if isinstance(node, (ast.Assign, ast.AugAssign,
                                                                              ast.AnnAssign))
                    for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
                    if isinstance(target, ast.Attribute)}
        methods[id(cls)] = {item.name for item in cls.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                            and not any(isinstance(d, (ast.Name, ast.Attribute)) and
                                        (d.id if isinstance(d, ast.Name) else d.attr) in
                                        ("property", "setter", "getter", "cached_property")
                                        for d in item.decorator_list)} - assigned
    issues: list[str] = []

    def shown(value: ast.expr, owner: ast.ClassDef | None) -> None:
        if isinstance(value, ast.Name) and value.id in callables:
            issues.append(f"{rel}:{value.lineno} {value.id} shown without (): prints <function {value.id} ...>")
        elif isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name) \
                and value.value.id in ("self", "cls") and owner is not None \
                and value.attr in methods.get(id(owner), set()):
            issues.append(f"{rel}:{value.lineno} {value.value.id}.{value.attr} shown without (): "
                          f"prints <bound method ...>")

    def visit(node: ast.AST, owner: ast.ClassDef | None) -> None:
        if isinstance(node, ast.ClassDef):
            owner = node
        if isinstance(node, ast.FormattedValue):
            shown(node.value, owner)
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in ("print", "str") and "print" not in stored:
                for arg in node.args:
                    shown(arg, owner)
            elif isinstance(func, ast.Attribute) and func.attr == "format" and isinstance(func.value, ast.Constant):
                for arg in node.args:
                    shown(arg, owner)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and isinstance(node.left, ast.Constant) \
                and isinstance(node.left.value, str):
            for arg in node.right.elts if isinstance(node.right, ast.Tuple) else [node.right]:
                shown(arg, owner)
        for child in ast.iter_child_nodes(node):
            visit(child, owner)
    visit(tree, None)
    return issues


def check_uncalled(session: CheckSession, trees: dict[str, ast.Module]) -> None:
    issues = [issue for rel, tree in trees.items() for issue in uncalled_functions(rel, tree)]
    session.check(
        "KO" if issues else "OK",
        "Functions called", "Fonctions appelées",
        f"{len(issues)} function(s) printed instead of called (missing ())" if issues
        else "no function printed instead of called",
        f"{len(issues)} fonction(s) affichée(s) au lieu d'être appelée(s) (() oubliées)" if issues
        else "aucune fonction affichée au lieu d'être appelée",
    )
    session.details(issues, 8)


def check_naming(session: CheckSession, trees: dict[str, ast.Module]) -> None:
    issues: list[str] = []
    for rel, tree in trees.items():
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and not PASCAL_RE.match(node.name):
                issues.append(f"{rel}:{node.lineno} class '{node.name}' should be PascalCase")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not (node.name.startswith("__") and node.name.endswith("__")) and not SNAKE_RE.match(node.name):
                    issues.append(f"{rel}:{node.lineno} function '{node.name}' should be snake_case")
    session.check(
        "KO" if issues else "OK",
        "Naming conventions", "Conventions de nommage",
        f"{len(issues)} naming issues" if issues else "PascalCase classes, snake_case functions",
        f"{len(issues)} erreurs de nommage" if issues else "classes en PascalCase, fonctions en snake_case",
        soft=True,
    )
    session.details(issues, 8)


def python_checks(ctx: Context, specs: tuple[ExerciseSpec, ...], *,
                  check_naming_conventions: bool = False) -> None:
    session = CheckSession(ctx)
    report = session.report
    expected_set = {rel for spec in specs for rel in spec.relative_files}
    packages = tuple(package.rstrip("/") + "/" for spec in specs for package in spec.packages)
    try:
        report.section("STRUCTURE")
        check_files(session, lambda rel: allowed_python_path(expected_set, rel) or rel.startswith(packages))
        present = check_expected_files(session, specs)
        root = ctx.options.directory
        extras = {spec.key: [rel for rel in exercise_files(spec, root, ctx.options.ignore_hidden)
                             if rel not in spec.relative_files] for spec in specs}
        present = [*present, *(rel for spec in specs for rel in extras[spec.key])]
        # Also include any other non-ignored .py files for syntax/flake8 if present
        root = ctx.options.directory
        all_py = sorted({
            *(rel for rel in present if rel.endswith(".py")),
            *(p.relative_to(root).as_posix()
              for p in project_files(root, ignore_hidden=ctx.options.ignore_hidden)
              if p.suffix == ".py" and p.is_file() and not p.is_symlink()),
        })
        required_typed = [rel for spec in specs if spec.require_type_hints
                          for rel in (*spec.relative_files, *extras[spec.key]) if rel in present]
        optional_typed = [rel for spec in specs if not spec.require_type_hints
                          for rel in (*spec.relative_files, *extras[spec.key]) if rel in present]

        report.section(session.text("STYLE & TYPING", "STYLE & TYPAGE"))
        trees = check_syntax(session, all_py)
        # files the subject asks for that are not Python (requirements.txt, .env.example…)
        present_py = [rel for rel in present if rel.endswith(".py")]
        required_typed = [rel for rel in required_typed if rel.endswith(".py")]
        optional_typed = [rel for rel in optional_typed if rel.endswith(".py")]
        check_flake8(session, present_py)
        check_mypy(session, required_typed, optional_typed,
                   {rel: spec.mypy_expected for spec in specs if spec.mypy_expected for rel in spec.relative_files})
        check_type_annotations(session, trees, required_typed, optional_typed)

        report.section("CODE")
        check_top_level_policy(session, trees, specs)
        check_authorized(session, trees, specs)
        check_uncalled(session, trees)
        if check_naming_conventions:
            check_naming(session, trees)
    finally:
        report.write(ctx.checks_file)
