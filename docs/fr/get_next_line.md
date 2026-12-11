# get_next_line

← [Documentation](../README.md) · 🇬🇧 [English version](../en/get_next_line.md)

Pas de Makefile dans ce projet : ftorture compile tes fichiers lui-même, dans son dossier
`build/` (rien n'est écrit dans ton dépôt), **une fois par `BUFFER_SIZE`**. Chaque taille
donne une ligne du rapport : 1, 2, 3, 5, 7, 10, 42, 100, 1024, 9999, 100 000,
10 000 000, la valeur par défaut (sans `-D`), 0 et -1.

- **Contenus** : fichier vide, une ligne avec ou sans `\n`, que des `\n`, lignes de
  `BUFFER_SIZE - 1`, `BUFFER_SIZE` et `BUFFER_SIZE + 1` caractères, lignes de 10 000 et
  100 000 caractères, 5 000 lignes d'un caractère, gros fichier de ~80 Ko, caractères
  non-ASCII.
- **Chaque ligne renvoyée** est comparée à celle attendue, doit être un bloc `malloc`
  assez grand (pas un pointeur vers un buffer `static`) ; après la dernière ligne,
  `get_next_line` doit renvoyer `NULL`, puis encore `NULL`.
- **Plus** : fins de ligne `\r\n`, lignes vides au début, les 255 octets non nuls,
  `read()` qui rend moins que demandé, même numéro de fd réutilisé après la fin (rien de
  l'ancien fichier ne doit revenir), fd ouvert en écriture seule, `/dev/null`, fd très
  grands (1024, 10 000, 65 535, `INT_MAX`, négatifs : un `stash[fd]` sans borne y crashe).
- **Autres fd** : entrée standard, **pipe** alimenté par petits morceaux (des `read`
  partiels), fd `-1`, jamais ouvert ou fermé, dossier.
- **Erreurs** : un `read()` qui renvoie `-1` au milieu du fichier (il faut renvoyer
  `NULL`, puis repartir proprement sur un nouveau fichier), malloc défaillant, fuites.
- **« Lit le minimum »** : `read` est instrumenté, et lire tout le fichier pour renvoyer
  la première ligne est une erreur.
- **Taille des `read()`** : chacun de tes `read()` doit demander exactement `BUFFER_SIZE`
  octets (« Read with a size different than BUFFER_SIZE ») ; sans `-D`, la valeur par
  défaut de ton header (lue par une petite sonde compilée avec). Seuls tes appels sont
  vérifiés (tes objets appellent `ftorture_student_read`, renommé avec `objcopy`), pas
  ceux du testeur.
- **Bonus** (fichiers `_bonus`) : fichiers lus en alternance, un fichier fini avant les
  autres, fd 1000, stdin, 50 fichiers ouverts en même temps, fd invalides entre deux
  lectures, et **une seule variable `static`** (vérifié avec `nm`). Les tests obligatoires
  tournent aussi sur la version bonus.
- **Vérifications** : les 3 fichiers à rendre (+ les 3 `_bonus`), compilation avec
  `-Wall -Wextra -Werror -D BUFFER_SIZE=42` **et sans `-D`**, uniquement `read`, `malloc`,
  `free` (`lseek` et la libft sont interdits), pas de variable globale, norminette,
  prototype, README avec l'algorithme.

**Tailles de buffer et fichiers au choix** : `-f` accepte n'importe quelle liste de
`BUFFER_SIZE` (`3,77,4096`, `100k` = 100 000, `10M`, `def`, les négatifs avec `-f=-5`) ; une taille hors de la liste
habituelle a sa propre ligne (8 au maximum) et passe aussi dans le bonus. `--file` remplace
les tests habituels par tes entrées : un fichier texte à toi, lu ligne à ligne et comparé à
son contenu, ou une taille (`64k`, `2M`) qui génère des lignes aléatoires de 0 à 200
caractères, une de 10 000, la dernière sans `\n`. Avec `--file`, le timeout par défaut
grandit avec la taille du fichier et rapetisse avec le `BUFFER_SIZE` (10 s + ~10 µs par
`read()`, 10 min max) ; `--timeout` le remplace.

**La Bible** : chaque passe lit aussi la Bible King James (4,3 Mo, 99 594 lignes, domaine
public, `data/bible-kjv.txt.gz`), un vrai gros fichier texte, avec une taille qui a du
sens pour le buffer : le livre entier de 32 à 10 000 (et sans `-D`), ses premiers
`BUFFER_SIZE × 50 000` octets en dessous de 32, ses 100 premiers Ko au-dessus de 10 000
(une stash de cette taille recopiée après chaque ligne ferait des Go de copies).

**Petits `BUFFER_SIZE` sans attendre 10 minutes** : les lignes très longues (100 000 et
300 000 caractères) sont coupées à 4096 `read()`, donc 4096 caractères avec
`BUFFER_SIZE=1`, toujours largement au-delà du buffer. Une stash refaite par un `strjoin`
après chaque `read()` est quadratique : avant, `BUFFER_SIZE=1` y passait des minutes et
finissait en `T`. La vraie ligne de 100 000 caractères est gardée dans un test ▲ « en moins
de 3 s » qui s'arrête au bout de 3 s et explique pourquoi, et `-e` mesure ce coût.

`BUFFER_SIZE=0`, les tailles négatives et `BUFFER_SIZE=10000000` comptent comme ▲ : le sujet
pose la question (un buffer de 10 Mo sur la pile crashe), à toi de savoir l'expliquer. Avec
une taille de 0 ou moins, `get_next_line` doit renvoyer `NULL`, sans crash ni fuite ; un
fichier qui ne compile pas avec (`char buf[BUFFER_SIZE]`) est aussi un ▲.
