# Understanding failures

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/failures.md)

## Understanding a failure (`-v`) and replaying it (`--repro`)

With `-v`, every ✘ / ▲ comes with everything needed to understand and reproduce it:

```
      ✘ #12 « dst NULL, size = 0 »  t_part1.c:429
        your function crashes (SIGSEGV · segmentation fault), but the reference does not
        expected  3
        actual    CRASH
        why       The real function (glibc, BSD, or the reference for functions
                  without an original) handles this input without crashing: …
        test      │ VS(ft_strlcat, "dst NULL, size = 0")
                  │ {
                  │  OUT("%zu", PICK(ft_strlcat, r_strlcat)(NULL, "abc", 0));
                  │ }
        call      ft_strlcat(NULL, "abc", 0);
        main.c    │ #include "libft.h"
                  │ …
                  │  ft_strlcat(NULL, "abc", 0);  /* expected: 3 · actual: CRASH */
                  cc -g main.c libft.a && valgrind ./a.out
        replay    torture libft ~/libft --repro 't_part1.c#97@ft_strlcat'
```

- **why**: what the error means and what to look at in your code, by kind of failure
  (segfault, read past the end of a guarded buffer, abort, timeout, leak, double free,
  unprotected malloc, result different from the original, ▲ protection…).
- **test**: the source of the test (or the macro line that generates it).
- **call** and **main.c**: the call that triggers the failure and a main to paste into
  your project (for get_next_line: a main that reads `test.txt`).
- **replay**: `--repro` rebuilds **only that test** with your code, without fork and with
  the real malloc, then runs it under **valgrind** when installed: the faulty line of
  your code is shown. The test data stays glued to a forbidden page (an over-read still
  crashes), the same failing malloc is reproduced (`mK` in the token), and so is the
  random seed. Add `--gdb` to debug it step by step.

```bash
torture libft ~/libft --repro 't_part1.c#97@ft_strlcat'          # valgrind
torture libft ~/libft --repro 't_part1.c#97@ft_strlcat' --gdb    # gdb
```

Without `-v`, the report stays compact; `ftorture.log` always contains the full details.

## Your function vs the real one

For twisted inputs (NULL, `n = 0`, overflows…), ftorture runs **your** function and the
**real** one in two separate processes, then compares:

| yours | the real one | verdict |
|---|---|---|
| crashes | crashes | ✔ OK: same behavior as the original |
| crashes | doesn't crash | ✘ **error**, even without `-s` (e.g. `ft_memcpy(NULL, NULL, 0)`) |
| doesn't crash | crashes | ▲ **speculative**: you protect where the libc doesn't |
| doesn't crash | doesn't crash | results must be identical |

For libft parts 2 and 3 (no libc original), the reference is a simple implementation
with no NULL protection.

▲ are warnings: they don't make ftorture fail, except with `-s`. It's up to you to
defend them during your evaluation.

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
