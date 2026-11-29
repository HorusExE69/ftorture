# Ajouter un test

← [Documentation](../README.md) · 🇬🇧 [English version](../en/adding-tests.md)

```
src/engine.c, memtrack.c, zft.h   moteur commun (fork, mémoire gardée, rapport)
src/libft/                        tests libft (t_part1-3.c) + références
src/printf/                       tests ft_printf (t_printf.c, t_printf_bonus.c)
src/gnl/                          tests get_next_line (t_gnl.c, t_gnl_bonus.c)
ftorture/projects/push_swap_tests.py   tests push_swap (Python pur, simulateur de piles)
protos/                           prototypes attendus
```

**libft :**

```c
TEST(ft_strlen, "mon test")
{
	EQ_SZ(ft_strlen("abc"), 3);
}

VS(ft_strlen, "comparé à la libc")
{
	OUT("%zu", PICK(ft_strlen, r_strlen)("abc"));
}
```

**ft_printf** (`pf_d`, `pf_s`, `pf_minus`… : la suite où le test apparaît) :

```c
TEST(pf_d, "mon test")
{
	PF("%d|%d", 42, -42);       /* même sortie + même retour que printf */
}

SPEC_TEST(pf_undef, "cas indéfini")
{
	PF("%05s", "ab");           /* ▲ seulement si différent de la glibc */
}
```

**get_next_line** (`GNL_SUITE` = la ligne du BUFFER_SIZE en cours) :

```c
TEST(GNL_SUITE, "mon test")
{
	static const char	d[] = "a\nb\n";
	int					fd = gnl_file(d, sizeof(d) - 1);

	EXPECT_FD(fd, d, sizeof(d) - 1, "mon fichier");   /* toutes les lignes + NULL */
	close(fd);
}
```

- **Assertions** : `CHECK`, `EQ_INT`, `EQ_SZ`, `EQ_PTR`, `EQ_STR`, `EQ_MEM`, `PF`
- **Variantes** : `SPEC_TEST` (▲), `VS` / `VS_SPEC` (comparé à la vraie fonction),
  `MTEST` (malloc défaillant, entre `ARM()` et `DISARM()`)
- **Helpers** : `gstr`, `gmem`, `gbuf` (mémoire gardée), `alloc_size`,
  `cap_open` / `cap_read`, `INPUT` (décrit l'entrée en cas d'échec)
