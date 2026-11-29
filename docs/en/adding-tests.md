# Adding a test

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/adding-tests.md)

```
src/engine.c, memtrack.c, zft.h   shared engine (fork, guarded memory, report)
src/libft/                        libft tests (t_part1-3.c) + references
src/printf/                       ft_printf tests (t_printf.c, t_printf_bonus.c)
src/gnl/                          get_next_line tests (t_gnl.c, t_gnl_bonus.c)
ftorture/projects/push_swap_tests.py   push_swap suites (pure Python, stack simulator)
protos/                           expected prototypes
```

**libft:**

```c
TEST(ft_strlen, "my test")
{
	EQ_SZ(ft_strlen("abc"), 3);
}

VS(ft_strlen, "compared to the libc")
{
	OUT("%zu", PICK(ft_strlen, r_strlen)("abc"));
}
```

**ft_printf** (`pf_d`, `pf_s`, `pf_minus`…: the suite the test belongs to):

```c
TEST(pf_d, "my test")
{
	PF("%d|%d", 42, -42);       /* same output + same return value as printf */
}

SPEC_TEST(pf_undef, "undefined case")
{
	PF("%05s", "ab");           /* ▲ only if it differs from glibc */
}
```

**get_next_line** (`GNL_SUITE` = the line of the current BUFFER_SIZE):

```c
TEST(GNL_SUITE, "my test")
{
	static const char	d[] = "a\nb\n";
	int					fd = gnl_file(d, sizeof(d) - 1);

	EXPECT_FD(fd, d, sizeof(d) - 1, "my file");   /* every line + NULL */
	close(fd);
}
```

- **Assertions**: `CHECK`, `EQ_INT`, `EQ_SZ`, `EQ_PTR`, `EQ_STR`, `EQ_MEM`, `PF`
- **Variants**: `SPEC_TEST` (▲), `VS` / `VS_SPEC` (compared to the real function),
  `MTEST` (failing malloc, between `ARM()` and `DISARM()`)
- **Helpers**: `gstr`, `gmem`, `gbuf` (guarded memory), `alloc_size`,
  `cap_open` / `cap_read`, `INPUT` (describes the input on failure)
