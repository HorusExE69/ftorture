# Modules Python : typage

← [Documentation](../README.md) · 🇬🇧 [English version](../en/python-modules.md)

Le typage est vérifié comme avec `mypy --strict` : **`mypy --strict`** sur les fichiers
des exercices (✘ là où le sujet impose le typage : tout py01 à py05, `ex7` de py00 ; ▲ ailleurs ;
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

## py04 · Data Archivist

Chaque script tourne dans un dossier temporaire à lui, avec l'`ancient_fragment.txt` du
sujet et quelques pièges (fichier illisible, dossier, UTF-8 invalide, fichier existant à
remplacer) : rien n'est écrit dans ton dépôt. Vérifié : le message d'usage, la sortie façon
cat, les erreurs `[Errno 2]` / `[Errno 13]` sans crash, le `#` ajouté à chaque ligne et le
fichier sauvé (créé ou remplacé), les erreurs `[STDERR]` sur stderr seulement en `ex2` (et
pas d'`input()`), `with` interdit avant `ex3`, `close()` appelé, et `secure_archive()` qui
renvoie `(bool, str)` en lecture et en écriture (l'action d'écriture est trouvée en essayant
`"w"`, `"write"`, `1`…). Le texte exact des exemples est un ▲.

## py05 · Code Nexus

`data_processor.py`, `data_stream.py`, `data_pipeline.py` à la racine, comme le demande le
sujet, les packages `ex3/` et `ex4/` avec `battle.py`, `capacitor.py` et `tournament.py`. Seuls `abc` et `typing` peuvent
être importés (plus tes packages en `ex3`/`ex4`) ; tous les builtins sauf `eval()` /
`exec()`. L'`ingest()` invalide voulu par le sujet donne une erreur mypy `[arg-type]` : elle
est acceptée. Les tests utilisent tes classes : méthodes abstraites, `validate()` sur des
données valides et invalides, `ingest()` qui lève, `output()` du plus ancien avec son rang,
le routage du flux, `output_pipeline()` avec un plugin en duck typing, un plugin CSV et un
plugin JSON valide, des fabriques qui n'exposent aucune entité concrète, une capacité qui
n'est pas une Creature, `transform()` / `revert()` qui changent `attack()`, des stratégies
choisies par `is_valid()`, une exception dédiée pour une paire invalide.

L'ancienne version du sujet (v3.1) n'avait que trois exercices, dans des dossiers `ex0/`
`ex1/` `ex2/`, avec tous les builtins autorisés : avec ce rangement, seuls ex0 à ex2 sont
exigés (ex3 / ex4 ne sont testés que s'ils sont là) et `eval()` / `exec()` sont acceptés.
