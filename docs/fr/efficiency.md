# Efficacité (`-e`)

← [Documentation](../README.md) · 🇬🇧 [English version](../en/efficiency.md)

```bash
torture libft ~/libft -e        # objectif 50 % (défaut)
torture gnl ~/get_next_line -t 30
```

Aussi une case dans le menu, juste sous verbose. Il n'y a pas d'implémentation de
référence : chaque charge de travail déclare le **travail minimal** d'une répétition,
ce qu'une implémentation parfaite ne peut pas éviter (`ft_strlen` sur 1000
caractères = 1 appel + 1000 octets lus ; `ft_putstr_fd` = la longueur + **un seul**
`write()` ; get_next_line = un `read()` par `BUFFER_SIZE` octets, chaque octet cherché
et copié une fois, un `malloc` par ligne). ftorture mesure une fois, **sur ta
machine**, le coût de chaque unité avec la boucle la plus serrée qui la fait
(compilée comme le tester, `-O0`, données dans le cache L1, la plus rapide de
plusieurs formes de boucle, meilleur temps sur 20) : tour de boucle, octet lu /
copié / écrit / comparé, appel, comparaison, chiffre, maillon de liste,
`malloc`+`free`, gros `malloc`, appel système, octet ramené par `read()`. Le **temps
parfait** est la somme.

**efficacité = temps parfait / ton vrai temps** : 100 % = aucun travail inutile. Ta
fonction tourne dans son propre processus (malloc non instrumenté), calibrée à
~15 ms de répétitions, meilleur temps par répétition sur 3 passes. Chaque fonction a
son `⚡ N%` sur sa ligne ; la jauge du bas montre la moyenne géométrique (chaque
valeur gardée entre 1 % et 200 %) avec un repère `┃` à l'objectif, les fonctions en
dessous et les principaux coûts de la machine. Un peu plus de 100 % peut arriver (le
code -O0 de ta boucle peut être un poil plus serré que la boucle de calibrage, ou tu
compiles en `-O2`). L'efficacité est indicative : elle ne fait jamais passer le run
en KO.

Ce qui coûte en général : un `write()` par caractère (un appel système coûte des
centaines d'opérations sur des octets : `ft_putstr_fd`, `ft_printf`), lire ou copier
deux fois les mêmes données (`ft_strlcpy` qui calcule la longueur puis copie,
`ft_split`), reparcourir une liste pour chaque maillon (`ft_lstmap`), une stash de
get_next_line refaite par un `strjoin` après chaque `read()` (quadratique en la
longueur d'une ligne) ou un buffer de `BUFFER_SIZE` alloué à chaque appel. Pas de
mesure de GNL sans `-D BUFFER_SIZE`.

Les charges de travail et leur `COST()` sont dans `src/*/b_*.c` ; `ftorture.log` donne
le temps parfait et le vrai temps de chaque fonction et tous les coûts de la machine
(`FTORTURE_BENCH_DEBUG=1` les affiche en direct).
