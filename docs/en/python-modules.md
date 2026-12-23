# Python modules: typing

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/python-modules.md)

Typing is checked like with `mypy --strict`: **`mypy --strict`** on the exercise files (✘
where the subject requires typing: all of py01 to py06b, py00's `ex7`; ▲ elsewhere; in py02's `ex2`
the `[operator]` error of the `"abc" + 1` the subject asks for is accepted), and, even
without mypy installed, an annotation check: every function (methods and nested functions
included) has typed parameters and a return type, and a generic type has its parameters
(`list[int]`, not `list`), in signatures and in variable annotations.

**Functions called** (every module, and A-Maze-ing): a function, class or method shown
instead of called — `f"{test}"`, `print(test)`, `str(self.describe)`, `"{}".format(test)`,
`"%s" % test` — is ✘. It prints `<function test at 0x...>` and the program does not
crash, so no behaviour test would see it. A property (`self.name`) is fine.

## py03 · Data Quest

Each exercise may use the builtins its subject lists, `str` / `int` / `float`, the built-in
exceptions, and the data structures introduced so far (`list` from `ex0`, `tuple` from `ex2`,
`set` from `ex3`, `dict` from `ex4`) with all their methods; anything else (`range()` before
`ex5`, `len()` in `ex2`, `max()` in `ex4`, `map()`…) is ✘ "Authorized functions". The tests
read the printed collections back (`ast.literal_eval`) and check the values and the logic:
the stats of `ex1`, the tuple and the distances of `ex2`, the union / intersection /
differences of `ex3` over 5 runs, the inventory of `ex4` (tie → first item, `N items` not
hard-coded, no crash on an empty or all-zero inventory), the 1000 events and the list that
`consume_event()` empties in `ex5`, the comprehensions of `ex6`. In `ex2`, `input()` after the
last line given stops the script with "a valid line was rejected" instead of a timeout. The
exact wording of each subject example is a ▲ ("mimic the example"), as is Ctrl-D in `ex2`.

## py04 · Data Archivist

Every script runs in a private temporary folder that holds the subject's
`ancient_fragment.txt` and a few traps (an unreadable file, a folder, invalid UTF-8, an
existing file to replace), so nothing is written into your repository. Checked: the
usage message, cat-like output, `[Errno 2]` / `[Errno 13]` errors without a crash, the
`#` added to each line and the saved file (created or replaced), `[STDERR]` errors on
stderr only in `ex2` (and no `input()` there), `with` forbidden before `ex3`, `close()`
called, and `secure_archive()` returning `(bool, str)` for read and write (the write
action is found by trying `"w"`, `"write"`, `1`…). The exact wording of the examples is a ▲.

## py05 · py06b · Code Nexus

`python-module-06b` is the v1.0 subject described here; `python-module-05` is the v3.1
one (see the end of this section). The key is chosen from the layout of the folder.

`data_processor.py`, `data_stream.py`, `data_pipeline.py` at the root, as the subject
asks, `ex3/` and `ex4/` packages
with `battle.py`, `capacitor.py` and `tournament.py`. Only `abc` and `typing` may be
imported (plus your own packages in `ex3`/`ex4`); every builtin but `eval()` / `exec()`.
The deliberate invalid `ingest()` gives a mypy `[arg-type]` error the subject asks to keep:
it is accepted. The tests use your classes directly: abstract methods, `validate()` on
valid and invalid data, `ingest()` raising, `output()` oldest first with its rank, the
stream routing, `output_pipeline()` with a duck-typed plugin, a CSV and a valid JSON
plugin, factories that expose no concrete entity, a capability that is not a Creature,
`transform()` / `revert()` changing `attack()`, strategies chosen by `is_valid()`, a
dedicated exception for an invalid pair. ▲: `output()` on an empty processor must raise a
clear exception (not a raw `IndexError: pop from empty list`), and the CSV plugin must quote
a value holding a comma or a quote (`"a,b","q""u"`).

The older version of the subject (v3.1) had only three exercises, in `ex0/` `ex1/` `ex2/`
folders, with every builtin allowed: in that layout only ex0–ex2 are required (ex3 / ex4
are tested only when they are there) and `eval()` / `exec()` are accepted.

## py05b · The Codex

- **ex0**: `ex0/construct.py` runs twice, with the global interpreter and inside a fresh
  `python3 -m venv lab_env` (as after `source lab_env/bin/activate`). Outside: the
  instructions (`python3 -m venv`, `activate`) and the current Python. Inside: the name
  `lab_env`, its path and its `site-packages`. `ex0/loading.py` runs in that empty venv:
  no crash, the missing reagents named with the pip and Poetry commands; when your machine
  has the declared reagents, it also runs with them and must show their versions.
  `requirements.txt` and `pyproject.toml` must declare the same reagents.
- **ex1**: `ex1/oracle.py` runs on a copy of `ex1/` (your own `.env` is never used) with
  no configuration (it must warn, not crash), with a `.env` written by the tester (its
  values must show), and with variables in the environment, which must win over `.env`
  (`load_dotenv(override=True)` is an error). `.gitignore` must ignore `.env`,
  `.env.example` must list the five variables. ▲: development and production must look
  different, and the secrets must not be printed.
- **ex2–ex4**: the package tree is imported from the root, as your scripts do: the exact
  strings of the elements, potions and `lead_to_gold()`, `import alchemy` exposes
  `create_air` but not `create_earth`, `recipes.py` has an absolute and a relative import,
  each script uses the import form the subject asks for, the light pair works in any import
  order, the dark pair fails with a circular `ImportError`. `sys.path` must never be
  modified. The examples' exact wording is a ▲; the `[attr-defined]` mypy error of
  `ft_alembic_1.py` is accepted.
