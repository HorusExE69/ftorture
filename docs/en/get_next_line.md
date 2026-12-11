# get_next_line

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/get_next_line.md)

This project has no Makefile: ftorture compiles your files itself, in its `build/`
folder (nothing is written in your repository), **once per `BUFFER_SIZE`**. Each size
is one line of the report: 1, 2, 3, 5, 7, 10, 42, 100, 1024, 9999, 100,000,
10,000,000, the default value (no `-D`), 0 and -1.

- **Contents**: empty file, one line with or without `\n`, only `\n`, lines of
  `BUFFER_SIZE - 1`, `BUFFER_SIZE` and `BUFFER_SIZE + 1` characters, lines of 10,000 and
  100,000 characters, 5,000 one-character lines, a ~80 KB file, non-ASCII characters.
- **Every returned line** is compared with the expected one and must be a large enough
  `malloc` block (not a pointer into a `static` buffer); after the last line,
  `get_next_line` must return `NULL`, then `NULL` again.
- **More**: `\r\n` line endings, empty lines at the start, the 255 non-zero bytes,
  `read()` returning less than asked, the same fd number reused after the end (nothing
  of the old file may come back), a write-only fd, `/dev/null`, very large fds (1024,
  10 000, 65 535, `INT_MAX`, negatives: an unbounded `stash[fd]` crashes there).
- **Other fds**: standard input, a **pipe** fed in small chunks (partial `read`s), fd
  `-1`, never opened or closed, a directory.
- **Errors**: a `read()` returning `-1` in the middle of the file (it must return
  `NULL`, then start cleanly on a new file), failing mallocs, leaks.
- **"Reads as little as possible"**: `read` is instrumented; reading the whole file to
  return the first line is an error.
- **`read()` size**: every `read()` of yours must ask for exactly `BUFFER_SIZE` bytes
  ("Read with a size different than BUFFER_SIZE"); without `-D`, the default of your
  header (read by a small probe compiled with it). Only your calls are checked (your
  objects call `ftorture_student_read`, renamed with `objcopy`), not the tester's.
- **Bonus** (`_bonus` files): files read in turn, one file ending before the others,
  fd 1000, stdin, 50 files open at once, invalid fds between two reads, and **a single
  `static` variable** (checked with `nm`). The mandatory tests also run on the bonus
  version.
- **Checks**: the 3 files to submit (+ the 3 `_bonus` ones), compilation with
  `-Wall -Wextra -Werror -D BUFFER_SIZE=42` **and without `-D`**, only `read`, `malloc`,
  `free` (`lseek` and the libft are forbidden), no global variable, norminette,
  prototype, README with the algorithm.

**Any buffer size, your own files**: `-f` takes any list of `BUFFER_SIZE`s
(`3,77,4096`, `100k` = 100 000, `10M`, `def`, negatives with `-f=-5`); a size outside the usual list gets its own
line (8 at most) and runs in the bonus too. `--file` replaces the usual tests with your
inputs: a text file of yours, read line by line and compared with its content, or a size
(`64k`, `2M`) that generates random lines of 0 to 200 characters, one of 10 000, the last
one without `\n`. With `--file`, the default timeout grows with the file size and shrinks
with the `BUFFER_SIZE` (10 s + ~10 µs per `read()`, 10 min at most); `--timeout` overrides it.

**The Bible**: every pass also reads the King James Bible (4.3 MB, 99 594 lines, public
domain, `data/bible-kjv.txt.gz`), a real big text file, with a size that makes sense for
the buffer: the whole book from 32 to 10 000 (and without `-D`), its first
`BUFFER_SIZE × 50 000` bytes below 32, its first 100 KB above 10 000 (a stash that size
copied after every line would mean gigabytes of copies).

**Small `BUFFER_SIZE`s without waiting 10 minutes**: very long lines (100 000 and 300 000
characters) are cut to 4096 `read()` calls, so 4096 characters with `BUFFER_SIZE=1`, still
far beyond the buffer. A stash rebuilt by a `strjoin` after every `read()` is quadratic:
`BUFFER_SIZE=1` used to spend minutes there and end in `T`. The real 100 000 character line
is kept in a ▲ "in less than 3 s" test that stops after 3 s and says why, and `-e` measures
that cost.

`BUFFER_SIZE=0`, negative sizes and `BUFFER_SIZE=10000000` count as ▲: the subject asks the
question (a 10 MB buffer on the stack crashes); you need to be able to explain it. With a
size of 0 or less, `get_next_line` must return `NULL`, without crash or leak; a file that
does not compile with it (`char buf[BUFFER_SIZE]`) is a ▲ too.
