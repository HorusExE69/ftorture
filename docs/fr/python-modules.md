# Modules Python : typage

← [Documentation](../README.md) · 🇬🇧 [English version](../en/python-modules.md)

Le typage est vérifié comme avec `mypy --strict` : **`mypy --strict`** sur les fichiers
des exercices (✘ là où le sujet impose le typage : tout py01 et py02, `ex7` de py00 ; ▲ ailleurs ;
dans `ex2` de py02, l'erreur `[operator]` du `"abc" + 1` voulu par le sujet est acceptée),
et, même sans mypy installé, une vérification des annotations : chaque fonction (méthodes
et fonctions imbriquées comprises) a ses paramètres et son retour typés, et un type
générique a ses paramètres (`list[int]`, pas `list`), dans les signatures comme dans les
annotations de variables.
