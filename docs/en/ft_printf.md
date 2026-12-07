# ft_printf

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/ft_printf.md)

Each call runs **your `ft_printf`**, then the **real `printf`** with the same
arguments, each with its output redirected to a file. ftorture compares the **output
byte by byte** (including the `\0` of `%c`) and the **return value**.

- **Mandatory part** (archive from `make`): every conversion `c s p d i u x X %`
  (limit values, `NULL` → `(null)` / `(nil)`, all 256 characters, `INT_MIN`,
  `UINT_MAX`, 64-bit pointers…), mixes, 24 arguments, outputs over 10,000 bytes, and
  fuzzing (random formats of up to 8 conversions).
- **Arguments read as an `int`**: every `%c %d %i %u %x %X` also gets an argument whose
  64-bit slot has **non-zero upper 32 bits**, in a register and on the stack (past the
  6th argument). `va_arg(ap, int)` reads the right value; `va_arg(ap, unsigned long)`
  prints `5a5a5a5affffffff` instead of `ffffffff` for `%x` and `-1`. That is the bug
  the moulinette finds and a plain `printf("%x", -1)` call hides (the register's upper
  bits are often 0). Same check through the bonus flags.
- **Bonus** (archive from `make bonus`, tested in a second pass): each flag (`-`, `0`,
  `.`, width, `#`, space, `+`), their interactions (`'-'` cancels `'0'`, `'+'` beats
  `' '`, `.0` with value 0…) and **5,000 random combinations** that are valid in C.
- **Undefined cases** (`%05s`, `%.3c`, `%#d`, `%+u`, `%s` NULL with precision, flags on
  `%%`…): ▲ only, when they differ from glibc.
- **Failing `write()`**: every `write()` of your code goes through a wrapper
  (`-Wl,--wrap=write`) that can make it fail (`-1`, `EIO`). When `write()` fails **on
  the 1st call** (closed stdout, as in `./a.out >&-`), `ft_printf` must return **`-1`**,
  like `printf`. When it fails **midway** (pipe closed by its reader, full disk), `-1`
  too, but only as ▲: a `write(1, "", 0)` at the start only covers the first case.
- **Memory**: leaks detected, and failing mallocs (no crash, no leak).
- **`NULL` format**: compared with the real function's crash (rule below).

If your Makefile has no `bonus` rule, only the mandatory part is tested and the summary
says so.
