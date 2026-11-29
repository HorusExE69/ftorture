# libft

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/libft.md)

- **Guarded memory**: test strings sit right before a forbidden page, so any read past
  the end crashes (`strlcat`, `strnstr`, `substr`, `memchr`…).
- **Instrumented malloc** (`-Wl,--wrap=malloc,--wrap=free`):
  - one byte written outside a block: crash; use after `free`: crash
  - **double free**: reported; **leaks**: any block not freed at the end of the test
  - allocation size checked (`strdup`, `itoa`, `split`…)
  - fresh blocks filled with `0xA5`: a `calloc` that doesn't zero shows up
  - **malloc protection** (`M`): the test is replayed with the 1st, 2nd, 3rd… malloc
    failing; it must return `NULL` with no crash and no leak (`ft_split`, `ft_lstmap`)
- **Fuzzing** against glibc (or BSD for `strlcpy`, `strlcat`, `strnstr`).
