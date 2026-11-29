# libft

← [Documentation](../README.md) · 🇬🇧 [English version](../en/libft.md)

- **Mémoire gardée** : les chaînes de test sont collées à une page interdite, donc la
  moindre lecture au-delà de la fin crashe (`strlcat`, `strnstr`, `substr`, `memchr`…).
- **malloc instrumenté** (`-Wl,--wrap=malloc,--wrap=free`) :
  - un octet écrit hors d'un bloc : crash ; utilisation après `free` : crash
  - **double free** : signalé ; **fuites** : tout bloc non libéré à la fin du test
  - taille allouée vérifiée (`strdup`, `itoa`, `split`…)
  - blocs neufs remplis de `0xA5` : un `calloc` qui ne met pas à zéro se voit
  - **protection des malloc** (`M`) : le test est rejoué en faisant échouer le 1er, le
    2e, le 3e… malloc ; il faut renvoyer `NULL` sans crash ni fuite (`ft_split`, `ft_lstmap`)
- **Fuzzing** contre la glibc (ou BSD pour `strlcpy`, `strlcat`, `strnstr`).
