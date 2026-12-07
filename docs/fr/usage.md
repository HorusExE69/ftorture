# Utilisation

← [Documentation](../README.md) · 🇬🇧 [English version](../en/usage.md)

La langue suit la locale (`fr_*` : français, sinon anglais). Utilise
`--lang fr` ou `--lang en` pour choisir la langue du menu, des tests et du rapport.

## Menu interactif

```bash
torture
```

Le TUI rétro original est conservé en Python : logo pixel, couleurs vertes et trois écrans.

1. **Projet** : LIBFT, FT_PRINTF, GNL, PUSH_SWAP, **PYTHON MODULES**, puis tes suites
   personnalisées (`↑ ↓`, `j/k`, ou un chiffre, puis Entrée). PYTHON MODULES ouvre un
   second menu avec chaque module Python (PY00, PY01…) ; `q` ou RETOUR revient au menu
   principal. Le projet du dossier courant est présélectionné (dans le sous-menu pour un
   module Python).
2. **Chemin** : valeur par défaut modifiable, complétion Tab et nouvelle saisie en cas d'erreur.
3. **Options** : Espace/Entrée coche le mode strict, verbose, efficacité, vérifications, norminette
   et ignorer les fichiers cachés ; sélectionner **LANCER LA TORTURE**. `q` quitte les menus.

Les options CLI sans projet initialisent le menu. `--lang fr` garde les libellés
français, `--no-color` garde la disposition sans couleurs. Le terminal et le curseur
sont restaurés à la sortie, même après une interruption.

## En ligne de commande

```bash
torture libft ~/libft                # une libft
torture printf ~/ft_printf           # un ft_printf (obligatoire + bonus)
torture gnl ~/get_next_line          # une get_next_line (tous les BUFFER_SIZE)
torture ~/ft_printf -s               # projet détecté tout seul
torture libft -f split,itoa -v       # quelques fonctions, avec tous les détails
torture printf -f %d,"flag -"        # quelques conversions / flags
torture printf -p 1                  # seulement la partie obligatoire
torture gnl -f 1,42,9999             # seulement ces BUFFER_SIZE
torture gnl -f 3,77,4096             # n'importe quels BUFFER_SIZE, même hors liste
torture gnl -f 1,42 --file mon.txt   # seulement ton fichier, avec ces BUFFER_SIZE
torture gnl --file 64k,2M            # fichiers générés de 64 Ko et 2 Mo
torture push_swap ~/push_swap -e     # un push_swap (+ checker), avec l'efficacité
torture ps -f errors,perf500 -v      # quelques suites push_swap, tous les détails
torture py00 ~/python-module-00 -v   # python-module-00 (Growing Code)
torture py01 ~/python-module-01 -c   # python-module-01 (Code Cultivation), mode chill
torture py02 ~/python-module-02      # python-module-02 (Garden Guardian)
torture py03 ~/python-module-03      # python-module-03 (Data Quest)
torture py04 ~/python-module-04      # python-module-04 (Data Archivist)
torture py05 ~/python-module-05      # python-module-05 (Code Nexus)
torture amazing ~/A-Maze-Ing         # A-Maze-ing
```

| Option | Effet |
|---|---|
| `-s`, `--speculative` | les erreurs spéculatives (▲) font échouer |
| `-v`, `--verbose` | chaque échec en entier : pourquoi, le code du test, l'appel, un `main.c`, la commande `--repro` |
| `--repro TEST` | recompile un test qui échoue seul avec ton code et le lance sous valgrind (`TEST` est donné par `-v`) |
| `--gdb` | avec `--repro` : lance le test sous gdb |
| `-e`, `--efficiency [N]` | compare chaque fonction à un temps « parfait » calculé pour cette machine, jauge en bas, objectif N % (défaut 50) |
| `-t`, `--target N` | objectif d'efficacité en % (1–100) ; active `-e` |
| `-f`, `--func LISTE` | libft : `ft_split,itoa` · printf : `%d,%s,flag -,précision .` · gnl : n'importe quels BUFFER_SIZE, `1,42,77,100k,def` · push_swap : `errors,simple,bench,perf100,checker…` · python : `ex0,ex7,ft_plot_area` |
| `-p`, `--part N` | libft : 1, 2 ou 3 · printf / gnl / push_swap : 1 (obligatoire) ou 2 (bonus) |
| `--file F\|TAILLE` | gnl : ne teste que ton fichier (comparé ligne à ligne à son contenu), ou un fichier généré de cette taille (`64k`, `2M`, 256M max) ; répétable, séparé par des virgules |
| `-q`, `--speed-mode` | run le plus rapide, les tests seuls : comme `--no-checks --no-norm --no-valgrind --no-sanitize` (pendant que tu corriges un bug, puis un run complet sans) |
| `-k`, `--checks-only` | l'inverse de `-q` : tout sauf la logique du code. Les vérifications du sujet (fichiers, Makefile, relink, norminette, includes, symboles, prototypes, flake8 / mypy) plus valgrind et les sanitizers ; les tests de comportement tournent en silence (les passes mémoire ont besoin de leurs verdicts, par ex. pour accepter un overflow qui s'annule) et ne sont ni affichés ni comptés. `-k --no-checks` : valgrind + sanitizers seuls. Incompatible avec `-q` et `-e` |
| `-c`, `--chill` | passe les vérifications style/hygiène KO (norminette, flake8/mypy, fichiers en trop, README, includes, hygiène Makefile) en avertissements (▲) |
| `--no-checks` | saute Makefile / norme / nm / prototypes / vérifs AST Python |
| `--no-norm` | saute norminette (C) ou flake8 / mypy (Python) |
| `--no-cache` | tout relancer même si rien n'a changé depuis le dernier run |
| `--no-valgrind` | saute la passe valgrind (memcheck) |
| `--no-sanitize` | saute la passe `-fsanitize=address,undefined` |
| `--no-hidden` | ignore les fichiers/dossiers cachés dans les vérifications des fichiers, includes et norminette |
| `--seed N` | graine du fuzzing (42 par défaut) |
| `--timeout S` | timeout par test (3 s par défaut, 10 s pour gnl, 20 s pour push_swap) |
| `--no-color` | sans couleurs |
| `--lang en\|fr` | choisir la langue de sortie |
| `--list-projects` | lister les projets et versions de sujet |
| `--update` | mettre à jour ftorture depuis GitHub, depuis n'importe quel dossier (= `python3 install.py --update` dans le dossier : avance rapide d'un `main` propre, puis réinstallation) |
| `--custom-tests-dir DIR` | remplacer le dossier par défaut des tests personnalisés |

Après installation, utilise `torture` depuis ton projet ou tout autre dossier ;
inutile de le lancer depuis le dépôt ftorture. Les chemins avec espaces sont acceptés.
Le lanceur est uniquement en Python ; aucun wrapper shell n'est fourni.
Conserve le dépôt : le lanceur installé y charge le code Python et les tests C.

À la fin, ftorture lance le `make fclean` de ton projet (libft, ft_printf, push_swap), même après
une erreur ou un Ctrl-C : il ne reste ni `.o`, ni archive, ni binaire. get_next_line est compilée dans le
dossier de ftorture, donc ton dépôt reste propre. Le rapport complet sans couleurs est écrit dans
`ftorture.log`, dans le dossier de ftorture, jamais dans ton projet.

## Tests personnalisés

Ajoute tes tests sans modifier ftorture : place des manifestes JSON versionnés et
leurs scripts dans `${XDG_CONFIG_HOME:-$HOME/.config}/ftorture/tests/`. Ils apparaissent
après les projets intégrés dans le menu principal avec un libellé cyan **[CUSTOM]**.
Chaque suite gère compilation/préparation, nettoyage, tests nommés, filtres,
parties, délais, codes de sortie attendus, avertissements spéculatifs et rapports.
N'exécute que des suites fiables : elles disposent de tes permissions, sans sandbox.

```bash
torture --custom-tests-dir ~/ftorture/examples/custom-tests custom-readme /chemin/projet -v
```

Le [guide des tests personnalisés](../custom-tests.md) décrit le format, un
exemple et les limites. Les tests C natifs restent extensibles via `Project`.
