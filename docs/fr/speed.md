# Vitesse

← [Documentation](../README.md) · 🇬🇧 [English version](../en/speed.md)

Sur une machine à 20 cœurs, un run complet (vérifications, tests, valgrind, sanitizers) :
libft **~6 s** (92 s avant), ft_printf **~4 s** (24 s), get_next_line **~9 s** (126 s), push_swap **~5 s** (11 s),
sans aucun test en moins :

- les enfants de test qui plantent exprès (tests `NULL`, crashs comparés à la libc) ne
  déclenchent plus de core dump ni le rapporteur de crash du système (apport) ;
- valgrind et les sanitizers démarrent dès le début, en arrière-plan, pendant les
  vérifications et les tests normaux (get_next_line : tous ses `BUFFER_SIZE` ;
  push_swap : ses exécutions sous valgrind et sous sanitizers, toutes en même temps), un
  processus par cœur (une ligne « ▶ valgrind + sanitizers… 5/16 » montre
  ce qu'il reste s'il faut encore attendre) ; ils tournent en parallèle, découpés test
  par test, et les gros tests de fuzzing sont coupés en tranches qui rejouent exactement
  les mêmes cas (le passage normal les affiche toujours comme un seul test) ; les 18
  passes `BUFFER_SIZE` de get_next_line sont compilées et lancées en même temps, puis
  affichées dans l'ordre habituel (avec `-e`, les passes normales restent l'une après
  l'autre pour que les mesures de temps restent justes) ;
- valgrind tourne sans `--track-origins` (qui double son coût) et ne relance avec que les
  tests qui ont une valeur non initialisée : le rapport est le même ;
- les passes sanitizers de get_next_line sautent le test chronométré « ligne de 100 000
  en moins de 3 s » (il attend 3 s sur une stash quadratique ; ce code est déjà vu par les
  lignes de 4096 et 10 000), la passe normale le garde ;
- **si rien n'a changé** depuis le dernier run (tes fichiers, ftorture, les options, les
  outils, le terminal), ses résultats sont réaffichés tout de suite, avec une ligne qui le
  dit ; `--no-cache` relance tout, et ce n'est jamais fait avec `-e` ni pour les tests
  personnalisés ;
- les prototypes sont vérifiés en une seule compilation (une par prototype seulement si
  elle échoue) ;
- les compilations sont gardées dans `build/cache` et réutilisées tant que la source, ses
  headers, les flags et le compilateur ne changent pas.
