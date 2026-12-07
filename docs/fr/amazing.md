# A-Maze-ing

← [Documentation](../README.md) · 🇬🇧 [English version](../en/amazing.md)

`torture amazing ~/A-Maze-Ing` (ou `torture ~/A-Maze-Ing` : un dossier avec
`a_maze_ing.py` est détecté). Sujet v2.3.

## Comment le programme est lancé

`python3 a_maze_ing.py <config>` depuis ton dossier, avec des configs que ftorture écrit
dans un dossier temporaire (le `OUTPUT_FILE` aussi). stdin est fermé et `$DISPLAY` est
retiré : l'affichage interactif s'arrête (ou atteint le timeout) une fois le labyrinthe
écrit, seul le fichier de sortie est jugé, comme par la Moulinette du sujet. S'il manque un
module avec `python3` (`mlx`…), le Python du `.venv` / `venv` du projet est essayé ; si
aucun ne l'a, le test dit de lancer `make install`.

## Ce qui est jugé dans le fichier de sortie

Les règles du sujet (et de son `maze_analyzer.py`) :

- **Format** : un chiffre hexadécimal par cellule, ligne par ligne, une ligne vide,
  l'entrée `x,y`, la sortie `x,y`, le plus court chemin en `N`/`E`/`S`/`W` ; chaque ligne
  finit par `\n`.
- **Validité** : la grille a la taille de la config, l'entrée et la sortie sont celles de
  la config, chaque mur partagé est codé pareil des deux côtés, la bordure est fermée.
- **Connexité** : chaque cellule est accessible depuis l'entrée, sauf les cellules
  fermées du motif « 42 ». Sans ces cellules, le programme doit afficher un message
  (qui parle de « 42 ») disant que le labyrinthe est trop petit ; à partir de 20x15, il faut
  au moins 8 cellules fermées.
- **Couloirs** : aucune zone ouverte de 3x3.
- **Chemin** : il suit des passages ouverts de l'entrée à la sortie, et c'est un plus court.
- **PERFECT=True** : aucune boucle.
- **PERFECT=False** (plateau Pac-Man) : les 4 coins et le centre (une des cellules du
  milieu pour une taille paire) sont des couloirs ouverts, au moins 2 boucles
  indépendantes, au plus 2 vrais culs-de-sac (un cul-de-sac fermé seulement par le « 42 »
  ou la bordure est toléré).

Tailles testées : 20x15, 30x20 avec entrée et sortie à l'intérieur, 40x8 (3 lancements),
6x5 (trop petit pour le « 42 »), 80x60 ; Pac-Man 20x15, 31x21 (3 lancements), 40x8, 24x18.

## Erreurs

Aucun argument, fichier de config absent, mauvaise syntaxe, clé obligatoire absente,
entrée hors du labyrinthe, entrée = sortie, taille 0 ou négative, `PERFECT=maybe` : un
message clair, jamais de traceback, jamais de blocage.

## Autres tests (▲ là où le sujet laisse le choix)

- ▲ `SEED=42` deux fois donne le même labyrinthe (le nom de la clé est libre : vérifie
  toi-même si ce n'est pas `SEED`).
- ▲ L'affichage interactif s'arrête en fin d'entrée sans traceback.
- Le `mazegen-*.whl` / `.tar.gz` à la racine s'installe avec `pip --no-deps --target` dans
  un dossier temporaire et expose une classe.

## Vérifications

Fichiers attendus (`a_maze_ing.py`, `Makefile`, `README.md`, `LICENSE.md`, `.gitignore`),
une config par défaut avec les 6 clés obligatoires, les règles `install run debug clean
lint` (`make -n lint` doit montrer `flake8` et `mypy` avec les 5 flags du sujet), le paquet
et de quoi le reconstruire (`pyproject.toml` / `setup.py`), le texte de licence, le README
(attribution 42, sections, algorithme, format de config, module réutilisable, équipe, usage
de l'IA), flake8, mypy avec les flags du lint (✘), `mypy --strict` (▲, facultatif dans le
sujet), des docstrings sur chaque fonction et classe, `open()` hors d'un `with` (▲).
