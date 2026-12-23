# Fly-in

← [Documentation](../README.md) · 🇬🇧 [English version](../en/flyin.md)

ftorture lance ton programme avec `python3 <script principal> <carte>` : le script est le
`.py` que lance `make -n run` (sinon `fly_in.py`, `main.py`...). L'entrée standard est
fermée et il n'y a pas de `$DISPLAY` (SDL utilise son pilote factice) : une fenêtre qui ne
s'ouvre pas, ou une boucle de fenêtre sans fin, ne pose pas de problème **une fois les tours
affichés** : le programme est arrêté dès que tous les drones sont livrés.

**La sortie.** Seules les lignes faites de jetons `D<ID>-<zone>` comptent (couleurs
retirées) ; un drone en route vers une zone restricted s'écrit `D<ID>-<depuis>-<vers>` (le
nom de la connexion). Les autres lignes (titres, `Turn 1:`...) sont ignorées : une ligne de
tour ne doit contenir que les jetons, comme le demande le sujet.

**Le juge** rejoue chaque tour avec les règles du sujet :

- un drone va dans une zone voisine, jamais une zone bloquée ; une zone restricted prend
  2 tours : la connexion d'abord, puis la zone au tour suivant (pas d'attente sur une
  connexion) ;
- après chaque tour, une zone contient au plus `max_drones` drones (1 par défaut ; pas de
  limite sur le départ et l'arrivée, même si leur ligne a un `max_drones`), une connexion
  porte au plus `max_link_capacity` drones ; une place libérée ce tour-ci est utilisable ce
  tour-ci ;
- chaque drone bouge au plus une fois par tour, un drone livré n'apparaît plus, et tous les
  drones sont livrés.

**Suites**

- **cartes du sujet** (fournies avec ftorture, `data/flyin/`) : valides, et au plus
  1,25 × l'optimum sur chacune des 9 cartes easy, medium et hard (obligatoire). L'optimum
  exact sur les 9 (bonus) et la carte challenger sont des ▲.
- **règles de déplacement** : des cartes écrites par le testeur — un drone, la file
  d'attente restricted du sujet, un raccourci bloqué, capacités de zone et de lien,
  `max_drones` sur départ / arrivée (pas une erreur), tags dans le désordre et commentaires,
  restricted contre priority, 100 drones.
- **erreurs de parsing** : pas d'argument, un fichier absent, puis 15 cartes cassées
  (nb_drones absent, 0 ou pas un nombre, deux départs, pas d'arrivée, zone en double,
  coordonnées, tiret dans un nom, zone inconnue, connexion en double `a-b` / `b-a`, type
  invalide, capacités ≤ 0, métadonnées cassées, ligne inconnue) : un message clair, pas de
  traceback, pas de simulation. Le message devrait donner la ligne (▲). Deux cartes
  insolubles (déconnectée, seulement par une zone bloquée) doivent être signalées, jamais
  par un traceback ni une exécution sans fin.

**Vérifications** : Makefile, README.md (+ algorithme, visuel, exemple, IA), .gitignore,
règles du Makefile et flags du lint, flake8, mypy avec les flags du lint (`--strict` pour
info), docstrings, aucune bibliothèque de graphes (networkx, graphlib...), fonctions hors
d'une classe (▲, `main()` à part), `open()` dans un `with`, et aucune fonction affichée au
lieu d'être appelée.
