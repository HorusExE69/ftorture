# ft_printf

← [Documentation](../README.md) · 🇬🇧 [English version](../en/ft_printf.md)

Chaque appel lance **ton `ft_printf`**, puis **le vrai `printf`** avec les mêmes
arguments, chacun avec sa sortie redirigée vers un fichier. On compare la **sortie
octet par octet** (y compris les `\0` de `%c`) et la **valeur de retour**.

- **Partie obligatoire** (archive de `make`) : chaque conversion `c s p d i u x X %`
  (valeurs limites, `NULL` → `(null)` / `(nil)`, les 256 caractères, `INT_MIN`,
  `UINT_MAX`, pointeurs 64 bits…), mélanges, 24 arguments, sorties de plus de
  10 000 octets, et du fuzzing (formats aléatoires jusqu'à 8 conversions).
- **Arguments lus comme un `int`** : chaque `%c %d %i %u %x %X` reçoit aussi un
  argument dont les 32 bits hauts de l'emplacement 64 bits sont **non nuls**, en
  registre et sur la pile (au-delà du 6e argument). `va_arg(ap, int)` lit ce qu'il
  faut ; un `va_arg(ap, unsigned long)` affiche `5a5a5a5affffffff` au lieu de
  `ffffffff` pour `%x` et `-1`. C'est le bug que la moulinette trouve et qu'un appel
  `printf("%x", -1)` normal cache (le registre a souvent ses bits hauts à 0). Même
  vérification à travers les flags du bonus.
- **Bonus** (archive de `make bonus`, testée dans une deuxième passe) : chaque flag
  (`-`, `0`, `.`, largeur, `#`, espace, `+`), leurs interactions (`'-'` annule `'0'`,
  `'+'` l'emporte sur `' '`, `.0` avec la valeur 0…) et **5 000 combinaisons aléatoires**
  valides selon la norme C.
- **Cas indéfinis** (`%05s`, `%.3c`, `%#d`, `%+u`, `%s` NULL avec précision, flags sur
  `%%`…) : ▲ seulement, s'ils diffèrent de la glibc.
- **`write()` qui échoue** : chaque `write()` de ton code passe par un wrapper
  (`-Wl,--wrap=write`) qui peut le faire échouer (`-1`, `EIO`). Si `write()` échoue
  **dès le 1er appel** (stdout fermé, comme `./a.out >&-`), `ft_printf` doit retourner
  **`-1`**, comme `printf`. S'il échoue **en cours de route** (pipe fermé par le
  lecteur, disque plein), `-1` aussi, mais ▲ seulement : un `write(1, "", 0)` au début
  ne protège que du premier cas.
- **Mémoire** : fuites détectées, et malloc rendu défaillant (pas de crash ni de fuite).
- **Format `NULL`** : comparé au crash de la vraie fonction (règle ci-dessous).

Si ton Makefile n'a pas de règle `bonus`, seule la partie obligatoire est testée et le
résumé le dit.
