# Sanitizers (`-fsanitize`)

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/sanitizers.md)

After the tests, libft, ft_printf, get_next_line and push_swap run again with **your code
rebuilt with `-fsanitize=address,undefined`** (AddressSanitizer + UndefinedBehaviorSanitizer),
without ftorture's malloc tracker so ASan sees the real heap. The same tests run silently
(for push_swap: each strategy from 3 to 500 numbers, `INT_MIN` / `INT_MAX`, errors,
`--bench`, the checker); only the reports count, in a **SANITIZERS** section before the
result:

- **signed integer overflow**, the classic "negation overflow": `-n` on `INT_MIN` in
  `ft_itoa`, `res * 10 + d` overflowing while reading `-2147483648` in `ft_atoi`,
  `ft_putnbr`…
- **out-of-bounds** accesses on the stack, globals and heap (even one byte, even without a
  crash), use after free, double free;
- invalid shifts (`1 << 32`), division by zero, invalid values.

Each problem gives `file.c:line`, the function and the first test that triggered it; ✘
in general, ▲ when it only happens in speculative tests (undefined inputs).

**Overflows that cancel out**: UBSan does not stop the program, so every test runs to its
end. When a signed integer overflow only happens in tests that get **the right result** in
the normal pass (for push_swap: exactly the output of your normal binary), it is noticed
but not an error: a ✔ "signed overflow that cancels out" line. Example:
`ft_atoi("-2147483648")` accumulating `2147483640 + 8` then multiplying by `-1` lands on
`INT_MIN` again. An overflow in a test with a wrong result stays ✘; an out-of-bounds
access never cancels out. `NULL`
dereferences stay with the normal tests (compared with the libc's crash). `--no-sanitize`
skips this pass; without the ASan/UBSan runtimes, the line is skipped.
