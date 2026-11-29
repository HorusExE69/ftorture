# Vérifications (libft et ft_printf)

← [Documentation](../README.md) · 🇬🇧 [English version](../en/checks.md)

**Sous-dossiers** : libft, ft_printf et push_swap peuvent ranger leurs sources et leurs
headers dans des sous-dossiers (`srcs/`, `includes/`…) ; le header est cherché à la racine
puis dans les sous-dossiers, et chaque dossier qui contient un `.h` sert de `-I` pour les
includes et les prototypes. Le `Makefile`, le `README.md` et l'archive restent à la racine.
get_next_line garde ses 3 fichiers à la racine, comme le demande le sujet.

Dans tous les projets, ce que les `.gitignore` du dossier ignorent (à la racine ou dans
un sous-dossier, avec `!`, `**`, `/` comme git) n'est pas dans ton rendu : les fichiers en
trop, les includes et norminette ne le regardent pas. La ligne « Fichiers en trop » dit
combien d'entrées ont été ignorées ainsi.

| Bloc | Détail |
|---|---|
| **Makefile** | règles `$(NAME) all clean fclean re` (+ `bonus` pour printf), **noms des fichiers bonus** (s'il y a une règle `bonus`, chaque `.c` compilé par `make bonus` mais pas par `make all`, et chaque header que seuls ces fichiers incluent, doit finir en `_bonus.c` / `_bonus.h` ; les fichiers partagés gardent leur nom ; ▲ seulement pour push_swap, dont le sujet liste `*.c` / `*.h` pour le checker), `cc`, `-Wall -Wextra -Werror` sur chaque fichier (lu avec `make -nB`, même avec des `@`), `ar` et pas libtool, pas de `-std=c99`, **relink** (y compris `make bonus`), `clean` / `fclean` |
| **Fichiers** | fichiers à rendre, **fichiers en trop en KO** (fichiers cachés hors `.git` / `.gitignore`, extensions inattendues comme `.py` `.cpp` `.txt` `.o`, dossiers vides ; ce que ton `.gitignore` ignore n'est jamais poussé, donc n'est pas compté), `README.md` (1re ligne en italique, Description / Instructions / Resources, + explication de l'algorithme pour printf) |
| **Code** | norminette (si installée), **`#include` inutiles** (un `<lib.h>` doit fournir quelque chose d'utilisé, un `"x.h"` du projet une de ses fonctions, structs, macros ou libs ; doublons aussi), **fonctions externes interdites** (tout sauf `malloc`, `free`, `write`, avec le fichier fautif ; pour ft_printf, les fonctions de ta `libft/` sont permises et ses propres appels externes vérifiés pareil, et **libft dans l'archive** est KO si `libftprintf.a` appelle une fonction de `libft/libft.a` sans la contenir : la correction lie `libftprintf.a` seule, il faut `cp libft/libft.a $(NAME)` avant `ar rcs`), **variables globales**, **pas de `main()`** (dans libft, ft_printf et get_next_line la correction lie son propre `main` : un `main` dans tes fichiers est ✘ ; ftorture le renomme en `ftorture_student_main` à l'édition de liens, donc les tests tournent quand même), fonctions auxiliaires non `static` (libft), fonctions présentes dans l'archive |
| **Prototypes** | chaque prototype du header comparé par le compilateur au **man Linux** / sujet, `t_list` exacte (libft), header qui compile seul |
