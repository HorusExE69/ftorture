# Python architecture and contributor interface

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/architecture.md)

The Python runner owns argument validation, project detection, compilation,
mandatory/bonus passes, C tester invocation, exit statuses, and cleanup. The
existing C test behavior is retained, including bilingual reports. Native subject checks in
`ftorture/subject/` produce `build/<project>/checks.txt`; compiler and tool probe
diagnostics are saved in `build/<project>/checks/`. Runs lock the checkout to
prevent concurrent executions from corrupting build files and reports.
Include-use analysis is heuristic: unresolved headers get no verdict. Review
findings involving complex macros or conditional compilation against the subject.

`ftorture/registry.py` combines bundled project modules and validated custom
manifests for CLI listing, selection, and the TUI. Add a project module under `ftorture/projects/`, implement the `Project` interface
(`validate`, `checks`, `run`, `cleanup`), and register its `PROJECT` in
`ftorture/projects/__init__.py`. The CLI/menu discover it from that registry.
Project metadata declares `requires_compiler` and `requires_makefile`; command-only
strategies need not inherit C tool dependencies or Makefile path validation.
Use `ArchiveProject` for Makefile archives or implement a source build strategy
like `GnlProject`. Reuse the native checks in `ftorture/subject/` with policies
appropriate to the new subject; `CheckReport` in `ftorture/checks.py` writes engine check
records without hand-building delimiters. See [the tester authoring skill](../../skills/ftorture-new-testers/SKILL.md).

```text
ftorture/cli.py           CLI, validation, lock, lifecycle
ftorture/registry.py      unified bundled/custom project registry
ftorture/runtime.py       options, subprocesses, artifacts, C-engine interface
ftorture/projects/       project registry and build/test strategies
ftorture/projects/custom.py  user manifest loading and command-suite strategy
ftorture/checks.py        check records and compiler/tool probes
ftorture/subject/        native file, Makefile, include, symbol and prototype checks
ftorture/ui.py, language.py  menu and English/French language selection
src/                     existing C engine, helpers, and test suites
```

Validate changes with `python3 -m unittest discover -s tests -v`. The tests use
temporary student fixtures. Integration cases compile/run the real C engine and
overwrite the checkout's `build/` files and `ftorture.log`; pseudo-terminal tests
exercise menu navigation, completion, and restoration. Exit codes: `0`
for passing selected tests, `1` for failed tests/checks, `2` for runner/build
errors, `130` for interruption. Skipped bonus tests are never reported as passes.
See [validation instructions](../validation.md) for a safe legacy-Bash/Python
comparison using temporary copies of a real libft project.
