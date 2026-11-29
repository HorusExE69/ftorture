# Architecture Python et ajout de projets

← [Documentation](../README.md) · 🇬🇧 [English version](../en/architecture.md)

Python gère les arguments, la détection, les compilations, les passes obligatoires
et bonus, les appels du moteur C, les codes de retour et le nettoyage. Le moteur C
conserve son comportement et les rapports bilingues. Les vérifications natives de `ftorture/subject/`
produisent `build/<projet>/checks.txt`. Les diagnostics du compilateur et des outils
sont dans `build/<projet>/checks/`. Un verrou protège les artefacts et rapports
contre les exécutions concurrentes.
L'analyse des includes est heuristique : aucun verdict sur un en-tête non résolu.
Vérifie manuellement les cas impliquant des macros complexes ou la compilation conditionnelle.

`ftorture/registry.py` réunit les projets intégrés et les manifestes personnalisés
pour la CLI et le TUI. Ajoute un module dans `ftorture/projects/`, implémente `Project` (`validate`,
`checks`, `run`, `cleanup`), puis enregistre `PROJECT` dans
`ftorture/projects/__init__.py`. La CLI et le menu utilisent ce registre.
Les métadonnées `requires_compiler` et `requires_makefile` permettent d'intégrer
des stratégies sans compilateur C ni Makefile.
`ArchiveProject` fournit la stratégie Makefile/archive ; `GnlProject` illustre la
compilation directe des sources. Les nouveaux projets doivent écrire leurs
vérifications en Python en réutilisant `ftorture/subject/` et `CheckReport`. Voir le
[skill de création de testeurs](../../skills/ftorture-new-testers/SKILL.md).

`ftorture/runtime.py` centralise les sous-processus, options et chemins ;
`ftorture/ui.py` et `language.py` gèrent le menu et la langue. Validation :
`python3 -m unittest discover -s tests -v`. Les tests utilisent des projets
temporaires mais écrasent `build/` et `ftorture.log`. Codes de retour : `0` succès,
`1` tests/vérifications en échec, `2` erreur du lanceur ou de compilation,
`130` interruption. Un bonus ignoré n'est jamais présenté comme validé.
Voir aussi le [guide de validation](../validation.md) pour comparer les versions
Bash et Python sur des copies temporaires d'un vrai projet libft.
