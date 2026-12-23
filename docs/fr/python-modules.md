# Modules Python : typage

← [Documentation](../README.md) · 🇬🇧 [English version](../en/python-modules.md)

Le typage est vérifié comme avec `mypy --strict` : **`mypy --strict`** sur les fichiers
des exercices (✘ là où le sujet impose le typage : tout py01 à py06b, `ex7` de py00 ; ▲ ailleurs ;
dans `ex2` de py02, l'erreur `[operator]` du `"abc" + 1` voulu par le sujet est acceptée),
et, même sans mypy installé, une vérification des annotations : chaque fonction (méthodes
et fonctions imbriquées comprises) a ses paramètres et son retour typés, et un type
générique a ses paramètres (`list[int]`, pas `list`), dans les signatures comme dans les
annotations de variables.

**Fonctions appelées** (tous les modules, et A-Maze-ing) : une fonction, une classe ou une
méthode affichée au lieu d'être appelée — `f"{test}"`, `print(test)`, `str(self.describe)`,
`"{}".format(test)`, `"%s" % test` — est ✘. Ça affiche `<function test at 0x...>` sans
planter, donc aucun test de comportement ne le verrait. Une property (`self.name`) est OK.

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

## py05 · py06b · Code Nexus

`python-module-06b` est le sujet v1.0 décrit ici ; `python-module-05` est la v3.1 (voir la
fin de cette section). La clé est choisie d'après le rangement du dossier.

`data_processor.py`, `data_stream.py`, `data_pipeline.py` à la racine, comme le demande le
sujet, les packages `ex3/` et `ex4/` avec `battle.py`, `capacitor.py` et `tournament.py`. Seuls `abc` et `typing` peuvent
être importés (plus tes packages en `ex3`/`ex4`) ; tous les builtins sauf `eval()` /
`exec()`. L'`ingest()` invalide voulu par le sujet donne une erreur mypy `[arg-type]` : elle
est acceptée. Les tests utilisent tes classes : méthodes abstraites, `validate()` sur des
données valides et invalides, `ingest()` qui lève, `output()` du plus ancien avec son rang,
le routage du flux, `output_pipeline()` avec un plugin en duck typing, un plugin CSV et un
plugin JSON valide, des fabriques qui n'exposent aucune entité concrète, une capacité qui
n'est pas une Creature, `transform()` / `revert()` qui changent `attack()`, des stratégies
choisies par `is_valid()`, une exception dédiée pour une paire invalide. ▲ : `output()` sur un
processeur vide doit lever une exception claire (pas un `IndexError: pop from empty list` brut),
et le plugin CSV doit entourer de guillemets une valeur qui contient une virgule ou un guillemet
(`"a,b","q""u"`).

L'ancienne version du sujet (v3.1) n'avait que trois exercices, dans des dossiers `ex0/`
`ex1/` `ex2/`, avec tous les builtins autorisés : avec ce rangement, seuls ex0 à ex2 sont
exigés (ex3 / ex4 ne sont testés que s'ils sont là) et `eval()` / `exec()` sont acceptés.

## py05b · The Codex

- **ex0** : `ex0/construct.py` est lancé deux fois, avec l'interpréteur global et dans un
  `python3 -m venv lab_env` tout neuf (comme après `source lab_env/bin/activate`). Dehors :
  les instructions (`python3 -m venv`, `activate`) et le Python courant. Dedans : le nom
  `lab_env`, son chemin et son `site-packages`. `ex0/loading.py` est lancé dans ce venv
  vide : pas de crash, les réactifs manquants nommés avec les commandes pip et Poetry ;
  si ta machine a les réactifs déclarés, il est aussi lancé avec eux et doit afficher leurs
  versions. `requirements.txt` et `pyproject.toml` doivent déclarer les mêmes réactifs.
- **ex1** : `ex1/oracle.py` est lancé sur une copie de `ex1/` (ton `.env` n'est jamais
  utilisé) sans configuration (il doit avertir, pas planter), avec un `.env` écrit par le
  testeur (ses valeurs doivent s'afficher), et avec des variables d'environnement, qui
  doivent l'emporter sur `.env` (`load_dotenv(override=True)` est une erreur). `.gitignore`
  doit ignorer `.env`, `.env.example` doit lister les cinq variables. ▲ : développement et
  production doivent se voir, et les secrets ne doivent pas être affichés.
- **ex2–ex4** : l'arborescence est importée depuis la racine, comme le font tes scripts :
  les chaînes exactes des éléments, des potions et de `lead_to_gold()`, `import alchemy`
  expose `create_air` mais pas `create_earth`, `recipes.py` a un import absolu et un
  relatif, chaque script utilise la forme d'import demandée, la paire light marche dans
  tous les ordres d'import, la paire dark échoue sur un `ImportError` circulaire.
  `sys.path` ne doit jamais être modifié. Le texte exact des exemples est un ▲ ; l'erreur
  mypy `[attr-defined]` de `ft_alembic_1.py` est acceptée.
