# Comprendre les erreurs

← [Documentation](../README.md) · 🇬🇧 [English version](../en/failures.md)

## Comprendre une erreur (`-v`) et la rejouer (`--repro`)

Avec `-v`, chaque ✘ / ▲ est accompagné de tout ce qu'il faut pour la comprendre et la
reproduire :

```
      ✘ #12 « dst NULL, size = 0 »  t_part1.c:429
        ta fonction crash (SIGSEGV · segmentation fault) alors que l'originale ne crash pas
        attendu   3
        obtenu    CRASH
        pourquoi  La vraie fonction (glibc, BSD, ou la référence pour les
                  fonctions sans original) traite cette entrée sans crasher : …
        test      │ VS(ft_strlcat, "dst NULL, size = 0")
                  │ {
                  │  OUT("%zu", PICK(ft_strlcat, r_strlcat)(NULL, "abc", 0));
                  │ }
        appel     ft_strlcat(NULL, "abc", 0);
        main.c    │ #include "libft.h"
                  │ …
                  │  ft_strlcat(NULL, "abc", 0);  /* attendu : 3 · obtenu : CRASH */
                  cc -g main.c libft.a && valgrind ./a.out
        rejouer   torture libft ~/libft --repro 't_part1.c#97@ft_strlcat'
```

- **pourquoi** : ce que veut dire l'erreur et quoi regarder dans ton code, selon le type
  d'échec (segfault, lecture après la fin d'un buffer gardé, abort, timeout, fuite,
  double free, malloc non protégé, résultat différent de l'original, protection ▲…).
- **test** : le code source du test (ou la ligne de macro qui le génère).
- **appel** et **main.c** : l'appel qui déclenche l'erreur et un main à coller dans ton
  projet (pour get_next_line : un main qui lit `test.txt`).
- **rejouer** : `--repro` recompile **ce test seul** avec ton code, sans fork et avec le
  vrai malloc, puis le lance sous **valgrind** s'il est installé : la ligne fautive de
  ton code s'affiche. Les données du test restent collées à une page interdite (une
  lecture de trop crashe toujours), le même malloc défaillant est reproduit (`mK` dans le
  jeton), et la même graine aléatoire. Ajoute `--gdb` pour le déboguer pas à pas.

```bash
torture libft ~/libft --repro 't_part1.c#97@ft_strlcat'          # valgrind
torture libft ~/libft --repro 't_part1.c#97@ft_strlcat' --gdb    # gdb
```

Sans `-v`, le rapport reste compact ; `ftorture.log` contient toujours tous les détails.

## Ta fonction face à la vraie

Pour les entrées tordues (NULL, `n = 0`, dépassements…), ftorture lance **ta**
fonction et **la vraie** dans deux processus séparés, puis compare :

| ta fonction | la vraie | verdict |
|---|---|---|
| crash | crash | ✔ OK : même comportement que l'originale |
| crash | pas de crash | ✘ **erreur**, même sans `-s` (ex : `ft_memcpy(NULL, NULL, 0)`) |
| pas de crash | crash | ▲ **spéculatif** : tu protèges alors que la libc ne le fait pas |
| pas de crash | pas de crash | les résultats doivent être identiques |

Pour les parties 2 et 3 de la libft (pas d'originale dans la libc), la référence est une
implémentation simple, sans protection contre NULL.

Les ▲ sont des avertissements : ils ne font pas échouer ftorture, sauf avec `-s`. À toi
de savoir les défendre en correction.

## Légende

| | |
|---|---|
| `✔` | ok |
| `✔` (cyan) | crash identique à la libc (accepté) |
| `✘` | erreur |
| `S` | crash (segfault, bus error, abort) |
| `T` | timeout, sûrement une boucle infinie |
| `L` | fuite mémoire |
| `M` | test de protection des malloc |
| `▲` | spéculatif |
