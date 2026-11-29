# Checks (libft and ft_printf)

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/checks.md)

**Subfolders**: libft, ft_printf and push_swap may keep their sources and headers in
subfolders (`srcs/`, `includes/`…); the header is looked for at the root, then in
subfolders, and every folder holding a `.h` is a `-I` for include and prototype checks. The
`Makefile`, `README.md` and the archive stay at the root. get_next_line keeps its 3 files at
the root, as its subject requires.

In every project, what the folder's `.gitignore` files ignore (at the root or in a
subfolder, with `!`, `**` and `/` as in git) is not part of your submission: extra-file,
include and norminette checks skip it. The "Extra files" line says how many entries were
left out this way.

| Area | Details |
|---|---|
| **Makefile** | rules `$(NAME) all clean fclean re` (+ `bonus` for printf), **bonus file names** (with a `bonus` rule, every `.c` built by `make bonus` but not by `make all`, and every header only those files include, must end in `_bonus.c` / `_bonus.h`; shared files keep their name; only ▲ for push_swap, whose subject lists `*.c` / `*.h` for the checker), `cc`, `-Wall -Wextra -Werror` on every file (read with `make -nB`, even with `@`), `ar` and not libtool, no `-std=c99`, **relink** (including `make bonus`), `clean` / `fclean` |
| **Files** | files to submit, **extra files are KO** (hidden files except `.git` / `.gitignore`, unexpected extensions such as `.py` `.cpp` `.txt` `.o`, empty folders), `README.md` (italic first line, Description / Instructions / Resources, + algorithm explanation for printf) |
| **Code** | norminette (if installed), **unused `#include`** (a `<lib.h>` must give something the file uses, a project `"x.h"` one of its functions, structs, macros or libs; duplicates too), **forbidden external functions** (anything but `malloc`, `free`, `write`, with the offending file; for ft_printf, the functions of your `libft/` are allowed and its own external calls checked the same way, and **libft in the archive** is KO when `libftprintf.a` calls a function of `libft/libft.a` without containing it: the evaluation links `libftprintf.a` alone, so `cp libft/libft.a $(NAME)` before `ar rcs`), **global variables**, **no `main()`** (in libft, ft_printf and get_next_line the evaluation links its own `main`: a `main` in your files is ✘; ftorture renames it to `ftorture_student_main` when linking, so the tests still run), non-`static` helpers (libft), functions present in the archive |
| **Prototypes** | every prototype in the header compared by the compiler against the **Linux man pages** / subject, exact `t_list` (libft), header compiles on its own |
