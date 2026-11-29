# push_swap

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/push_swap.md)

Subject v1.2 (the new one, with `--simple`, `--medium`, `--complex`, `--adaptive` and
`--bench`). ftorture runs `make`, then `make bonus` when there is a bonus rule, and executes
**your binaries** `./push_swap` and `./checker`. Every output is replayed on a built-in
stack simulator: stdout must hold only operations (`sa sb ss pa pb ra rb rr rra rrb rrr`),
one per line, that leave `a` sorted and `b` empty.

- **Arguments**: no argument (nothing is printed), `INT_MIN` / `INT_MAX`, negatives;
  ▲ a single string `"3 2 1"`, `+3`, `007`.
- **Errors** (`Error\n` on stderr, nothing on stdout): not an integer, `1.5`, `12a`, `+`,
  `-`, overflows (`2147483648`, `-2147483649`, 20 digits), duplicates, with or without a
  selector; ▲ `""`, `" "`, `+1 1`, `0 -0`, unknown flag, two selectors.
- **Already sorted**: no operation, whatever the strategy.
- **2 to 5 numbers**: every permutation of 3, 4 and 5 numbers; ▲ 3 numbers in at most 3
  moves, 5 numbers in at most 12 (what the evaluation expects), `2 1` in one `sa`.
- **Each strategy** (`--simple`, `--medium`, `--complex`, `--adaptive`): 2 to 500 numbers,
  random, reversed, `INT_MIN` / `INT_MAX`. `--adaptive`: one input per regime of the subject
  (disorder < 0.2, 0.2–0.5, ≥ 0.5), and no flag = `--adaptive`. ▲ **growth**: the operation
  count is measured at 100 then 400 numbers (`ops ~ n^e`); `--medium` must stay under
  n^1.75, `--complex` and `--adaptive` under n^1.4. ▲ the strategies must give different
  outputs.
- **`--bench`**: stdout unchanged; on stderr the disorder in % with 2 decimals (checked
  against the subject's formula), the strategy name and its `O(...)` class, the total and
  the count of each of the 11 operations; ▲ `--simple --bench` in the other order,
  `--bench` on a sorted input.
- **Performance** (default strategy, random lists): 5 lists of 100 numbers under 2000
  operations and 5 of 500 under 12000 (the subject's minimum); ▲ "good" (< 1500 / < 8000)
  and "excellent" (< 700 / < 5500) on the worst of 10 / 5 lists. A random list has a
  disorder close to 0.5: when it falls in the subject's medium regime (0.2 to 0.5),
  `--adaptive` must use its O(n√n) there, so going over the limit is only a ▲. Every sort is
  also confirmed by the **official checker** `checker_linux` when one is found (`--checker
  PATH`, else the project folder, then `~/Downloads`): it is copied executable into
  `build/`, your file is left as it is.
- **`checker` bonus**: the subject's examples, `OK` / `KO` (b not empty, empty list),
  operations on empty stacks, random lists of the 11 operations compared with the
  simulator, sorting 100 and 500 numbers, your push_swap's output, no argument; errors
  (invalid arguments, duplicates, overflows, instructions `foo`, `SA`, `" sa"`, `"sa "`,
  `rrrr`); ▲ empty line, `sa` without a final `\n`.
- **Checks**: files (`Makefile`, `*.c`, `*.h`, `README.md`, a `libft/` folder), rules
  `$(NAME) all clean fclean re` (+ `bonus`), `cc -Wall -Wextra -Werror`, relink,
  `make clean` / `fclean` (`push_swap` and `checker`), README (algorithm, both logins and
  each one's contribution), norminette, includes, only `read`, `write`, `malloc`, `free`,
  `exit` (`nm` on the `.o` files your Makefile made), no global variable (nor a `static`
  global, ▲), and **valgrind** on sorts, errors, `--bench` and the checker: a leak or an
  invalid access = ✘, still reachable = ▲. Without valgrind the line is skipped.

With `-e`, push_swap's efficiency is not a time: it is your **average operation count**
on 20 lists of 100 and 8 lists of 500 numbers, compared with the subject's "excellent"
threshold (100 % = 700 or 5500 operations). The 50 % target (default) therefore means
1400 and 11 000 operations.
