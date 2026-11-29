# Sanitizers (`-fsanitize`)

← [Documentation](../README.md) · 🇬🇧 [English version](../en/sanitizers.md)

Après les tests, libft, ft_printf, get_next_line et push_swap repassent avec **ton code
recompilé en `-fsanitize=address,undefined`** (AddressSanitizer + UndefinedBehaviorSanitizer),
sans le traqueur de malloc de ftorture pour qu'ASan voie le vrai tas. Les mêmes tests
tournent en silence (pour push_swap : chaque stratégie de 3 à 500 nombres, `INT_MIN` /
`INT_MAX`, les erreurs, `--bench`, le checker) ; seuls les rapports comptent, dans une
section **SANITIZERS** avant le résultat :

- **dépassement d'entier signé**, l'« annulation d'overflow » classique : `-n` sur
  `INT_MIN` dans `ft_itoa`, `res * 10 + d` qui dépasse en lisant `-2147483648` dans
  `ft_atoi`, `ft_putnbr`…
- accès **hors limites** sur la pile, les globales et le tas (même d'un octet, même sans
  crash), use after free, double free ;
- décalages invalides (`1 << 32`), division par zéro, valeurs invalides.

Chaque problème donne `fichier.c:ligne`, la fonction et le premier test qui l'a
déclenché ; ✘ en général, ▲ s'il n'arrive que dans des tests spéculatifs (entrées
indéfinies).

**Overflows qui s'annulent** : UBSan ne stoppe pas le programme, donc chaque test va au
bout. Si un dépassement d'entier signé n'arrive que dans des tests qui ont **le bon
résultat** à la passe normale (pour push_swap : exactement la même sortie que ton binaire
normal), il est remarqué mais ce n'est pas une erreur : ligne ✔ « overflow signé qui
s'annule ». Exemple : `ft_atoi("-2147483648")` qui accumule `2147483640 + 8` puis
multiplie par `-1` retombe sur `INT_MIN`. Un overflow dans un test au mauvais résultat
reste ✘ ; un accès hors limites n'est jamais compensé. Les déréférencements de `NULL` restent l'affaire des tests normaux (comparés
au crash de la libc). `--no-sanitize` saute cette passe ; si le compilateur n'a pas les
runtimes ASan/UBSan, la ligne est sautée.
