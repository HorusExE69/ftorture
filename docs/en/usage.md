# Usage

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/usage.md)

## Interactive menu

```bash
torture
```

The original retro TUI is preserved in Python, with its pixel logo, green scanlines,
and three screens:

1. **Project**: LIBFT, FT_PRINTF, GNL, PUSH_SWAP, **PYTHON MODULES**, then your custom
   suites (`↑ ↓`, `j/k`, or a digit, then Enter). PYTHON MODULES opens a second menu with
   each Python module (PY00, PY01…); `q` or BACK returns to the main menu. The current
   project is preselected (in the submenu for a Python module).
2. **Path**: editable default, Tab completion, and validation with retry.
3. **Options**: Space/Enter toggles strict mode, verbose, efficiency, checks, norminette, and
   ignore-hidden; select **START TESTING** to run. `q` quits either menu.

Command-line options supplied without a target initialize the menu. `--lang fr`
restores the original French labels; `--no-color` preserves the layout without colors.
Terminal settings and cursor visibility are restored on exit or interruption.

## Command line

```bash
torture libft ~/libft                # a libft
torture printf ~/ft_printf           # a ft_printf (mandatory + bonus)
torture gnl ~/get_next_line          # a get_next_line (every BUFFER_SIZE)
torture ~/ft_printf -s               # project detected automatically
torture libft -f split,itoa -v       # a few functions, with every detail
torture printf -f %d,"flag -"        # a few conversions / flags
torture printf -p 1                  # mandatory part only
torture gnl -f 1,42,9999             # only these BUFFER_SIZEs
torture gnl -f 3,77,4096             # any BUFFER_SIZE, even outside the list
torture gnl -f 1,42 --file mine.txt  # only your file, with these BUFFER_SIZEs
torture gnl --file 64k,2M            # generated files of 64 KB and 2 MB
torture push_swap ~/push_swap -e     # a push_swap (+ checker), with efficiency
torture ps -f errors,perf500 -v      # a few push_swap suites, every detail
torture py00 ~/python-module-00 -v   # python-module-00 (Growing Code)
torture py01 ~/python-module-01 -c   # python-module-01 (Code Cultivation), chill mode
torture py02 ~/python-module-02      # python-module-02 (Garden Guardian)
torture py03 ~/python-module-03      # python-module-03 (Data Quest)
torture py04 ~/python-module-04      # python-module-04 (Data Archivist)
torture py05 ~/python-module-05      # python-module-05 (Code Nexus)
torture amazing ~/A-Maze-Ing         # A-Maze-ing
```

| Option | Effect |
|---|---|
| `-s`, `--speculative` | speculative errors (▲) make the run fail |
| `-v`, `--verbose` | every failure in full: why it fails, the test's code, the call, a `main.c`, the `--repro` command |
| `--repro TEST` | rebuild one failing test alone with your code and run it under valgrind (`TEST` is printed by `-v`) |
| `--gdb` | with `--repro`: run the test under gdb |
| `-e`, `--efficiency [N]` | compare each function with a "perfect" time computed for this machine, gauge at the bottom, target N% (default 50) |
| `-t`, `--target N` | efficiency target in % (1–100); turns `-e` on |
| `-f`, `--func LIST` | libft: `ft_split,itoa` · printf: `%d,%s,flag -,précision .` · gnl: any BUFFER_SIZEs, `1,42,77,100k,def` · push_swap: `errors,simple,bench,perf100,checker…` · python: `ex0,ex7,ft_plot_area` |
| `-p`, `--part N` | libft: 1, 2 or 3 · printf / gnl / push_swap: 1 (mandatory) or 2 (bonus) |
| `--file F\|SIZE` | gnl: test only your file (compared line by line with its content), or a generated file of that size (`64k`, `2M`, 256M max); repeatable, comma-separated |
| `-q`, `--speed-mode` | fastest run, the tests only: same as `--no-checks --no-norm --no-valgrind --no-sanitize` (use it while fixing a bug, then run once without it) |
| `-k`, `--checks-only` | the opposite of `-q`: everything but the code logic. The subject checks (files, Makefile, relink, norminette, includes, symbols, prototypes, flake8 / mypy) plus valgrind and the sanitizers; the behaviour tests run silently (the memory passes need their verdicts, e.g. to accept an overflow that cancels out) and are neither shown nor counted. `-k --no-checks`: valgrind + sanitizers alone. Cannot be combined with `-q` or `-e` |
| `-c`, `--chill` | downgrade style/hygiene check KOs (norminette, flake8/mypy, extra files, README, includes, Makefile hygiene) to warnings (▲) |
| `--no-checks` | skip Makefile / norm / nm / prototype / Python AST checks |
| `--no-norm` | skip norminette (C) or flake8 / mypy (Python) |
| `--no-cache` | run everything even if nothing changed since the last run |
| `--no-valgrind` | skip the valgrind (memcheck) pass |
| `--no-sanitize` | skip the `-fsanitize=address,undefined` pass |
| `--no-hidden` | ignore hidden files/folders in extra-file, include-use and norminette checks |
| `--seed N` | fuzzing seed (default 42) |
| `--timeout S` | per-test timeout (default 3 s, 10 s for gnl, 20 s for push_swap) |
| `--no-color` | no colors |
| `--lang en\|fr` | override the detected output language |
| `--list-projects` | list supported project modules and subject versions |
| `--update` | update ftorture from GitHub from any folder (= `python3 install.py --update` in the checkout: fast-forward of a clean `main`, then reinstall) |
| `--custom-tests-dir DIR` | use user test manifests from this directory instead of the default config location |

After installation, use `torture` from your project directory or any other folder;
you do not need to start it from the ftorture checkout. Paths containing spaces
are supported. The launcher is Python-only; no shell wrappers are provided.
Keep the checkout in place: the installed launcher loads its Python code and C suites.

At the end, ftorture runs your project's `make fclean` (libft, ft_printf, push_swap), even after an
error or a Ctrl-C: no `.o` file, archive or binary is left behind. get_next_line is compiled in the
ftorture folder, so your repository stays clean. A full plain-text report is written to `ftorture.log`, in
the ftorture folder, never inside your project.

## Custom tests

Write your own tests without editing ftorture: put versioned JSON manifests and
scripts in `${XDG_CONFIG_HOME:-$HOME/.config}/ftorture/tests/`. They appear after
the bundled projects in the main menu with a distinct cyan **[CUSTOM]** label.
Each suite supports build/cleanup commands, named tests, filters, parts, timeouts,
expected exit codes, speculative verdicts, and logs. Only run trusted suites:
commands execute with your permissions and are not sandboxed.

```bash
torture --custom-tests-dir ~/ftorture/examples/custom-tests custom-readme /path/to/project -v
```

See the [custom-test guide](../custom-tests.md) for the schema, example, and
limitations. Native C projects remain independently extensible through `Project`.
