# Python modules: typing

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/python-modules.md)

Typing is checked like with `mypy --strict`: **`mypy --strict`** on the exercise files (✘
where the subject requires typing: all of py01, py02 and py03, py00's `ex7`; ▲ elsewhere; in py02's `ex2`
the `[operator]` error of the `"abc" + 1` the subject asks for is accepted), and, even
without mypy installed, an annotation check: every function (methods and nested functions
included) has typed parameters and a return type, and a generic type has its parameters
(`list[int]`, not `list`), in signatures and in variable annotations.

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
