# Installation

← [Documentation](../README.md) · 🇬🇧 [English version](../en/installation.md)

```bash
git clone https://github.com/HorusExE69/ftorture.git ~/ftorture
cd ~/ftorture && python3 install.py
```

`install.py` crée directement le lanceur Python exécutable `~/.local/bin/torture`.
Aucun alias. Tu dois ajouter `~/.local/bin` au PATH. L'installateur détecte le shell
actuel (ou utilise `$SHELL`) et vérifie sa configuration : `.zshrc` pour zsh
(`$ZDOTDIR` respecté), `.bashrc` pour bash, `config.fish` pour fish
(`$XDG_CONFIG_HOME` respecté), `.profile` pour sh/dash/ksh. Si l'entrée manque, il
affiche la ligne puis **demande ton autorisation** avant de l'ajouter. Un refus ou
une installation non interactive ne modifie rien : ajoute alors la ligne toi-même.
Les entrées existantes ne sont pas dupliquées. La réinstallation supprime
les anciens lanceurs de `~/.local/applications` uniquement s'ils appartiennent à ftorture.
Vérifie que `~/.local/bin` est dans ton `PATH` (redémarre le shell si besoin).
Le lanceur conserve le dossier courant et transmet tous les arguments.
Pour mettre à jour un dépôt `main` propre depuis le **dépôt original**
(`https://github.com/HorusExE69/ftorture.git`), lance `torture --update` depuis n'importe quel dossier
(pareil que `python3 install.py --update` dans le dossier de ftorture).
Les modifications locales et les historiques divergents ne sont pas écrasés.
Supprime tout ancien alias `torture` restant dans ta configuration shell.

Pour désinstaller la commande : `python3 install.py --delete --confirm`.
Les deux options sont obligatoires. Seuls
le lanceur géré `~/.local/bin/torture` et sa cible historique gérée sont supprimés.
Les fichiers étrangers sont refusés ; le PATH, les autres commandes, le dépôt et
les tests personnalisés sont conservés. La commande peut être répétée sans risque.
