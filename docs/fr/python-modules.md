# Modules Python : typage

← [Documentation](../README.md) · 🇬🇧 [English version](../en/python-modules.md)

Le typage est vérifié comme avec `mypy --strict` : **`mypy --strict`** sur les fichiers
des exercices (✘ là où le sujet impose le typage : tout py01, py02 et py03, `ex7` de py00 ; ▲ ailleurs ;
dans `ex2` de py02, l'erreur `[operator]` du `"abc" + 1` voulu par le sujet est acceptée),
et, même sans mypy installé, une vérification des annotations : chaque fonction (méthodes
et fonctions imbriquées comprises) a ses paramètres et son retour typés, et un type
générique a ses paramètres (`list[int]`, pas `list`), dans les signatures comme dans les
annotations de variables.

## py03 · Data Quest

Chaque exercice peut utiliser les builtins listés par le sujet, `str` / `int` / `float`, les
exceptions intégrées, et les structures déjà introduites (`list` dès `ex0`, `tuple` dès `ex2`,
`set` dès `ex3`, `dict` dès `ex4`) avec toutes leurs méthodes ; le reste (`range()` avant `ex5`,
`len()` en `ex2`, `max()` en `ex4`, `map()`…) est ✘ « Fonctions autorisées ». Les tests
relisent les collections affichées (`ast.literal_eval`) et vérifient les valeurs et la
logique : stats de `ex1`, tuple et distances de `ex2`, union / intersection / différences de
`ex3` sur 5 lancements, inventaire de `ex4` (égalité → premier objet, `N items` pas en dur,
pas de crash sur un inventaire vide ou tout à 0), les 1000 événements et la liste vidée par
`consume_event()` en `ex5`, les compréhensions de `ex6`. En `ex2`, un `input()` après la
dernière ligne donnée arrête le script avec « a valid line was rejected » au lieu d'un
timeout. Le texte exact de chaque exemple du sujet est un ▲ (« mimic the example »), comme
Ctrl-D en `ex2`.
