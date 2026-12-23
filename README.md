# 🔥 ftorture — 42 tester: libft, ft_printf, get_next_line, push_swap, Python modules & A-Maze-ing

🇫🇷 [Version française](README.fr.md)

> *Your code will talk.*

**ftorture** puts your project to the question: every test runs in its own process,
face to face with the **real** libc function (or an isolated Python interpreter for Python modules). It watches how it crashes, what it leaks,
and what it reads outside its memory.

| Project | Subject | What is tested |
|---|---|---|
| **libft** | v19.3 | all 43 functions (parts 1, 2 and 3), ~400 tests + fuzzing |
| **ft_printf** | v12.1 | `cspdiuxX%` + bonus `-0.`, width, `# +`, ~22,000 calls compared with `printf` |
| **get_next_line** | v14.3 | 15 `BUFFER_SIZE`s (negatives too), files, stdin, pipe, `read` errors, multi-fd bonus |
| **push_swap** | v1.2 | errors, the 4 strategies, `--bench`, 100 / 500 number thresholds, valgrind, `checker` bonus |
| **A-Maze-ing** (`amazing`) | v2.3 | the output file of many configs judged (walls, connectivity, 42, no 3x3, shortest path, perfect / Pac-Man), config errors, Makefile, `mazegen` package, flake8, mypy |
| **Fly-in** (`flyin`) | v3.1 | the turns replayed by an independent judge (moves, restricted zones in 2 turns, zone and link capacities, delivery), the 10 subject maps against their optimum (≤ 1.25 ×), trap maps, 100 drones, parsing errors with their line, unsolvable maps, Makefile, flake8, mypy, OOP |
| **py00** (`python-module-00`) | v3.0 | *Growing Code*: `ex0`–`ex7`, I/O, recursion, type annotations, `flake8`, `mypy --strict`, AST checks |
| **py01** (`python-module-01`) | v3.2 | *Code Cultivation*: `ex0`–`ex6`, OOP, encapsulation, inheritance, `flake8`, `mypy --strict`, AST checks |
| **py02** (`python-module-02`) | v3.0 | *Garden Guardian*: `ex0`–`ex4`, exceptions (`try`/`except`/`finally`, `raise`, custom exceptions), `flake8`, `mypy --strict`, AST checks |
| **py03** (`python-module-03`) | v3.1 | *Data Quest*: `ex0`–`ex6`, collections (`sys.argv`, lists, tuples, sets, dicts, generators, comprehensions), `flake8`, `mypy --strict`, AST checks |
| **py04** (`python-module-04`) | v3.0 | *Data Archivist*: `ex0`–`ex3`, files (`open`/`close`, errors, `input()`, `sys.stdin`/`stderr`, `with`), run in a temporary folder, `flake8`, `mypy --strict` |
| **py05** (`python-module-05`) | v3.1 | *Code Nexus*: `ex0/`–`ex2/`, `ABC`, polymorphism, stream routing, `Protocol` plugins (CSV, JSON), `flake8`, `mypy --strict` |
| **py05b** (`python-module-05b`) | v1.0 | *The Codex*: `ex0`–`ex4`, venv inside / outside, pip and Poetry reagents, `.env` with python-dotenv (the environment wins), `__init__.py` exposure, absolute / relative imports, a circular import that survives and one that explodes, `flake8`, `mypy --strict` |
| **py06b** (`python-module-06b`) | v1.0 | *Code Nexus*: `ex0`–`ex4`, `ABC`, polymorphism, `Protocol` plugins (valid CSV and JSON), abstract factory + capability (`ex3/`), abstract strategy (`ex4/`), `flake8`, `mypy --strict` |

Inspired by [Caesarovich/zft](https://github.com/Caesarovich/zft): a C test engine
with modular Python orchestration. Requires **Linux**, **Python 3.10+**, `cc`,
`make`, and `nm`. Installation, orchestration, and subject checks use Python only.
No pip packages are needed; norminette is optional.

## Quick start

```bash
git clone https://github.com/HorusExE69/ftorture.git ~/ftorture
cd ~/ftorture && python3 install.py
```

```bash
torture                          # interactive menu
torture libft ~/libft            # a project, every check and test
torture ~/get_next_line -f 1,42  # detected automatically, only these BUFFER_SIZEs
torture printf ~/ft_printf -v    # every failure in detail
torture libft ~/libft -q          # quick: the tests only (no checks, valgrind, sanitizers)
torture libft ~/libft -k          # the opposite: everything but the code logic (checks, norm, valgrind, sanitizers)
torture --update                 # update ftorture from GitHub, from any folder
```

Installation details: [docs/en/installation.md](docs/en/installation.md) · every
option: [docs/en/usage.md](docs/en/usage.md).

## Documentation

Everything is in [`docs/`](docs/README.md) (English and French).

**Getting started**

| | |
|---|---|
| [Installation](docs/en/installation.md) | install, update, uninstall, PATH, language |
| [Usage](docs/en/usage.md) | interactive menu, command line, every option, custom tests |

**Projects**

| | |
|---|---|
| [libft](docs/en/libft.md) | the 43 functions, parts 1 to 3 |
| [ft_printf](docs/en/ft_printf.md) | mandatory, bonus, arguments read as an int |
| [get_next_line](docs/en/get_next_line.md) | every BUFFER_SIZE, the Bible, your own files (`--file`) |
| [push_swap](docs/en/push_swap.md) | the 4 strategies, `--bench`, thresholds, official checker, bonus |
| [Python modules](docs/en/python-modules.md) | py00 to py06b: mypy --strict and annotations |
| [A-Maze-ing](docs/en/amazing.md) | the output file judged, errors, Makefile, mazegen package |
| [Fly-in](docs/en/flyin.md) | the turns judged, the subject maps vs their optimum, parsing errors |

**Checks and results**

| | |
|---|---|
| [Checks](docs/en/checks.md) | files, Makefile, norminette, includes, symbols, prototypes |
| [Understanding failures](docs/en/failures.md) | `-v`, `--repro`, crashes vs the libc, legend |
| [Valgrind](docs/en/valgrind.md) | memcheck: invalid reads/writes, uninitialised values |
| [Sanitizers](docs/en/sanitizers.md) | ASan + UBSan, overflows that cancel out |
| [Efficiency](docs/en/efficiency.md) | `-e`: your time vs a perfect time |

**Inside ftorture**

| | |
|---|---|
| [Speed](docs/en/speed.md) | what runs in parallel, result reuse, `--no-cache` |
| [Python architecture](docs/en/architecture.md) | projects, checks, engine interface |
| [Adding a test](docs/en/adding-tests.md) | C macros and helpers |

Also: [custom test manifests](docs/custom-tests.md) · [validation notes](docs/validation.md) ·
[agent skills](skills/) · [examples](examples/).

## Legend

| | |
|---|---|
| `✔` | ok |
| `✔` (cyan) | crashed exactly like the libc (accepted) |
| `✘` | error |
| `S` | crash (segfault, bus error, abort) |
| `T` | timeout, probably an infinite loop |
| `L` | memory leak |
| `M` | malloc protection test |
| `▲` | speculative |

## License

GPL-3.0, like the original project.
