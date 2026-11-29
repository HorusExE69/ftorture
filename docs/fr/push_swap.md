# push_swap

← [Documentation](../README.md) · 🇬🇧 [English version](../en/push_swap.md)

Sujet v1.2 (le nouveau, avec `--simple`, `--medium`, `--complex`, `--adaptive` et
`--bench`). ftorture lance `make`, puis `make bonus` s'il y a une règle bonus, et exécute
**tes binaires** `./push_swap` et `./checker`. Chaque sortie est rejouée sur un simulateur
de piles intégré : stdout ne doit contenir que des opérations (`sa sb ss pa pb ra rb rr
rra rrb rrr`), une par ligne, qui laissent `a` trié et `b` vide.

- **Arguments** : aucun argument (rien ne s'affiche), `INT_MIN` / `INT_MAX`, négatifs ;
  ▲ une seule chaîne `"3 2 1"`, `+3`, `007`.
- **Erreurs** (`Error\n` sur stderr, rien sur stdout) : pas un entier, `1.5`, `12a`, `+`,
  `-`, dépassements (`2147483648`, `-2147483649`, 20 chiffres), doublons, avec ou sans
  sélecteur ; ▲ `""`, `" "`, `+1 1`, `0 -0`, flag inconnu, deux sélecteurs.
- **Déjà trié** : aucune opération, quelle que soit la stratégie.
- **2 à 5 nombres** : toutes les permutations de 3, 4 et 5 nombres ; ▲ 3 nombres en 3 coups
  max, 5 nombres en 12 coups max (ce que la correction attend), `2 1` en un `sa`.
- **Chaque stratégie** (`--simple`, `--medium`, `--complex`, `--adaptive`) : 2 à 500 nombres,
  aléatoires, inversés, `INT_MIN` / `INT_MAX`. `--adaptive` : une entrée par régime du sujet
  (désordre < 0.2, 0.2–0.5, ≥ 0.5), et sans flag = `--adaptive`. ▲ **croissance** : le
  nombre d'opérations est mesuré à 100 puis 400 nombres (`ops ~ n^e`) ; `--medium` doit
  rester sous n^1.75, `--complex` et `--adaptive` sous n^1.4. ▲ les stratégies doivent
  donner des sorties différentes.
- **`--bench`** : stdout inchangé, sur stderr le désordre en % à 2 décimales (vérifié avec
  le calcul du sujet), le nom de la stratégie et sa classe `O(...)`, le total et le compte
  de chacune des 11 opérations ; ▲ `--simple --bench` dans l'autre ordre, `--bench` sur
  une entrée triée.
- **Performances** (stratégie par défaut, listes aléatoires) : 5 listes de 100 nombres
  sous 2000 opérations et 5 de 500 sous 12000 (minimum du sujet) ; ▲ « bien » (< 1500 /
  < 8000) et « excellent » (< 700 / < 5500) sur le pire cas de 10 / 5 listes. Une liste
  aléatoire a un désordre proche de 0.5 : si elle tombe dans le régime medium du sujet
  (0.2 à 0.5), `--adaptive` doit y utiliser son O(n√n), donc dépasser la limite n'y est
  qu'un ▲. Chaque tri est aussi confirmé par le **checker officiel** `checker_linux` s'il
  est trouvé (`--checker CHEMIN`, sinon le dossier du projet, puis `~/Downloads`) : il est
  copié exécutable dans `build/`, ton fichier n'est pas modifié.
- **Bonus `checker`** : les exemples du sujet, `OK` / `KO` (b non vide, liste vide),
  opérations sur piles vides, listes aléatoires des 11 opérations comparées au simulateur,
  tri de 100 et 500 nombres, la sortie de ton push_swap, sans argument ; erreurs
  (arguments invalides, doublons, dépassements, instructions `foo`, `SA`, `" sa"`, `"sa "`,
  `rrrr`) ; ▲ ligne vide, `sa` sans `\n` final.
- **Vérifications** : fichiers (`Makefile`, `*.c`, `*.h`, `README.md`, un dossier
  `libft/`), règles `$(NAME) all clean fclean re` (+ `bonus`), `cc -Wall -Wextra -Werror`,
  relink, `make clean` / `fclean` (`push_swap` et `checker`), README (algorithme, les 2
  logins et la contribution de chacun), norminette, includes, uniquement `read`, `write`,
  `malloc`, `free`, `exit` (`nm` sur les `.o` produits par ton Makefile), pas de variable
  globale (ni `static` globale, ▲), et **valgrind** sur des tris, des erreurs, `--bench` et
  le checker : fuite ou accès invalide = ✘, still reachable = ▲. Sans valgrind, la ligne
  est sautée.

Avec `-e`, l'efficacité de push_swap n'est pas un temps : c'est ta **moyenne
d'opérations** sur 20 listes de 100 et 8 listes de 500 nombres, comparée au seuil
« excellent » du sujet (100 % = 700 ou 5500 opérations). L'objectif à 50 % (défaut)
correspond donc à 1400 et 11 000 opérations.
