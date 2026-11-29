# Python modules: typing

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/python-modules.md)

Typing is checked like with `mypy --strict`: **`mypy --strict`** on the exercise files (✘
where the subject requires typing: all of py01 and py02, py00's `ex7`; ▲ elsewhere; in py02's `ex2`
the `[operator]` error of the `"abc" + 1` the subject asks for is accepted), and, even
without mypy installed, an annotation check: every function (methods and nested functions
included) has typed parameters and a return type, and a generic type has its parameters
(`list[int]`, not `list`), in signatures and in variable annotations.
