# Valgrind (memcheck)

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/valgrind.md)

Like at the evaluation, libft, ft_printf and get_next_line run again **under valgrind**
(push_swap already did in its checks): your code rebuilt with `-g` (so there is a
`file.c:line` even when your Makefile has no `-g`), the same tests, without ftorture's
malloc tracker so valgrind sees every block. A **VALGRIND** section lists, as ✘, every
error in your code:

- `Invalid read` / `Invalid write` (one byte past a block, use after free…);
- `Conditional jump or move depends on uninitialised value(s)`, `Use of uninitialised
  value`, `Syscall param … uninitialised byte(s)`: where the value is used, and the
  `malloc` that created it (`--track-origins`): a `ft_calloc` that is not zeroed, a string
  without its `'\0'`, an array read before it is filled;
- `Invalid free`, `Mismatched free`, `Source and destination overlap`.

`NULL` dereferences and libc-matching crashes stay with the normal tests, and leaks with
the tracker. get_next_line runs under valgrind with `BUFFER_SIZE` 1 and 42, without the
Bible or the 10 000 / 100 000 lines (same code, minutes of memcheck). `--no-valgrind` skips this
pass; without valgrind installed, the line is skipped.
