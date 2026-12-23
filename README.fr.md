# 🔥 ftorture — testeur 42 : libft, ft_printf, get_next_line, push_swap, modules Python & A-Maze-ing

🇬🇧 [English version](README.md)

> *Ton code va parler.*

**ftorture** fait passer ton projet à la question : chaque test tourne dans son propre
processus, face à la **vraie** fonction de la libc (ou dans un interpréteur Python isolé pour les modules Python). On regarde comment il crashe, ce
qu'il fuit et ce qu'il lit en dehors de sa mémoire.

| Projet | Sujet | Ce qui est testé |
|---|---|---|
| **libft** | v19.3 | les 43 fonctions (parties 1, 2 et 3), ~400 tests + fuzzing |
| **ft_printf** | v12.1 | `cspdiuxX%` + bonus `-0.`, largeur, `# +`, ~22 000 appels comparés à `printf` |
| **get_next_line** | v14.3 | 15 `BUFFER_SIZE` (négatifs compris), fichiers, stdin, pipe, erreurs de `read`, bonus multi-fd |
| **push_swap** | v1.2 | erreurs, les 4 stratégies, `--bench`, seuils 100 / 500 nombres, valgrind, bonus `checker` |
| **A-Maze-ing** (`amazing`) | v2.3 | le fichier de sortie de nombreuses configs jugé (murs, connexité, 42, pas de 3x3, plus court chemin, parfait / Pac-Man), erreurs de config, Makefile, paquet `mazegen`, flake8, mypy |
| **Fly-in** (`flyin`) | v3.1 | les tours rejoués par un juge indépendant (déplacements, zones restricted en 2 tours, capacités de zone et de lien, livraison), les 10 cartes du sujet face à leur optimum (≤ 1,25 ×), cartes pièges, 100 drones, erreurs de parsing avec leur ligne, cartes insolubles, Makefile, flake8, mypy, POO |
| **py00** (`python-module-00`) | v3.0 | *Growing Code* : `ex0`–`ex7`, I/O, récursion, typage, `flake8`, `mypy --strict`, vérifs AST |
| **py01** (`python-module-01`) | v3.2 | *Code Cultivation* : `ex0`–`ex6`, POO, encapsulation, héritage, `flake8`, `mypy --strict`, vérifs AST |
| **py02** (`python-module-02`) | v3.0 | *Garden Guardian* : `ex0`–`ex4`, exceptions (`try`/`except`/`finally`, `raise`, exceptions perso), `flake8`, `mypy --strict`, vérifs AST |
| **py03** (`python-module-03`) | v3.1 | *Data Quest* : `ex0`–`ex6`, collections (`sys.argv`, listes, tuples, sets, dicts, générateurs, compréhensions), `flake8`, `mypy --strict`, vérifs AST |
| **py04** (`python-module-04`) | v3.0 | *Data Archivist* : `ex0`–`ex3`, fichiers (`open`/`close`, erreurs, `input()`, `sys.stdin`/`stderr`, `with`), lancés dans un dossier temporaire, `flake8`, `mypy --strict` |
| **py05** (`python-module-05`) | v3.1 | *Code Nexus* : `ex0/`–`ex2/`, `ABC`, polymorphisme, routage du flux, plugins `Protocol` (CSV, JSON), `flake8`, `mypy --strict` |
| **py05b** (`python-module-05b`) | v1.0 | *The Codex* : `ex0`–`ex4`, venv dedans / dehors, réactifs pip et Poetry, `.env` avec python-dotenv (l'environnement l'emporte), ce qu'expose `__init__.py`, imports absolus / relatifs, un import circulaire qui tient et un qui explose, `flake8`, `mypy --strict` |
| **py06b** (`python-module-06b`) | v1.0 | *Code Nexus* : `ex0`–`ex4`, `ABC`, polymorphisme, plugins `Protocol` (CSV et JSON valides), fabrique abstraite + capacité (`ex3/`), stratégie abstraite (`ex4/`), `flake8`, `mypy --strict` |

Inspiré de [Caesarovich/zft](https://github.com/Caesarovich/zft) : moteur C et
orchestration Python modulaire. Dépendances : **Linux**, **Python 3.10+**, `cc`,
`make` et `nm`. Installation, orchestration et vérifications sont en Python.
Aucun paquet pip requis ; norminette reste facultative.

## Démarrage rapide

```bash
git clone https://github.com/HorusExE69/ftorture.git ~/ftorture
cd ~/ftorture && python3 install.py
```

```bash
torture                          # menu interactif
torture libft ~/libft            # un projet, toutes les vérifications et tous les tests
torture ~/get_next_line -f 1,42  # projet détecté tout seul, seulement ces BUFFER_SIZE
torture printf ~/ft_printf -v    # le détail de chaque erreur
torture libft ~/libft -q          # rapide : les tests seuls (sans vérifs, valgrind, sanitizers)
torture libft ~/libft -k          # l'inverse : tout sauf la logique du code (vérifs, norme, valgrind, sanitizers)
torture --update                 # mettre à jour ftorture depuis GitHub, depuis n'importe quel dossier
```

Installation en détail : [docs/fr/installation.md](docs/fr/installation.md) · toutes
les options : [docs/fr/usage.md](docs/fr/usage.md).

## Documentation

Tout est dans [`docs/`](docs/README.md) (en français et en anglais).

**Démarrer**

| | |
|---|---|
| [Installation](docs/fr/installation.md) | installer, mettre à jour, désinstaller, PATH, langue |
| [Utilisation](docs/fr/usage.md) | menu interactif, ligne de commande, toutes les options, tests perso |

**Projets**

| | |
|---|---|
| [libft](docs/fr/libft.md) | les 43 fonctions, parties 1 à 3 |
| [ft_printf](docs/fr/ft_printf.md) | obligatoire, bonus, arguments lus comme un int |
| [get_next_line](docs/fr/get_next_line.md) | tous les BUFFER_SIZE, la Bible, tes fichiers (`--file`) |
| [push_swap](docs/fr/push_swap.md) | les 4 stratégies, `--bench`, seuils, checker officiel, bonus |
| [Modules Python](docs/fr/python-modules.md) | py00 à py06b : mypy --strict et annotations |
| [A-Maze-ing](docs/fr/amazing.md) | le fichier de sortie jugé, erreurs, Makefile, paquet mazegen |
| [Fly-in](docs/fr/flyin.md) | les tours jugés, les cartes du sujet face à l'optimum, erreurs de parsing |

**Vérifications et résultats**

| | |
|---|---|
| [Vérifications](docs/fr/checks.md) | fichiers, Makefile, norminette, includes, symboles, prototypes |
| [Comprendre les erreurs](docs/fr/failures.md) | `-v`, `--repro`, crashs vs la libc, légende |
| [Valgrind](docs/fr/valgrind.md) | memcheck : lectures/écritures invalides, valeurs non initialisées |
| [Sanitizers](docs/fr/sanitizers.md) | ASan + UBSan, overflows qui s'annulent |
| [Efficacité](docs/fr/efficiency.md) | `-e` : ton temps face à un temps parfait |

**Dans ftorture**

| | |
|---|---|
| [Vitesse](docs/fr/speed.md) | ce qui tourne en parallèle, réutilisation, `--no-cache` |
| [Architecture Python](docs/fr/architecture.md) | projets, vérifications, interface du moteur |
| [Ajouter un test](docs/fr/adding-tests.md) | macros et helpers C |

Aussi : [manifestes de tests perso](docs/custom-tests.md) · [notes de validation](docs/validation.md) ·
[skills pour agents](skills/) · [exemples](examples/).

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

## Licence

GPL-3.0, comme le projet d'origine.
