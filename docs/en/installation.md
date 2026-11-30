# Installation

← [Documentation](../README.md) · 🇫🇷 [Version française](../fr/installation.md)

```bash
git clone https://github.com/HorusExE69/ftorture.git ~/ftorture
cd ~/ftorture && python3 install.py
```

`install.py` creates the executable Python launcher `~/.local/bin/torture` directly.
No shell aliases are needed. You need `~/.local/bin` on PATH. The installer detects
the running shell (falling back to `$SHELL`) and checks its configuration: `.zshrc`
for zsh (`$ZDOTDIR` supported), `.bashrc` for bash, `config.fish` for fish
(`$XDG_CONFIG_HOME` supported), or `.profile` for sh/dash/ksh. If the entry is missing,
it shows the line to add and **asks permission** to append it. Declining or installing
non-interactively leaves configuration untouched; add the displayed line yourself.
Existing PATH entries are not duplicated. Reinstalling removes
old launchers in `~/.local/applications` only if they are ftorture-managed.
Ensure `~/.local/bin` is on your `PATH` (restart your shell if necessary).
The launcher keeps your current directory and passes all arguments through.
To fast-forward a clean `main` checkout from the **original** repository
(`https://github.com/HorusExE69/ftorture.git`), run `torture --update` from any folder
(the same as `python3 install.py --update` in the checkout).
Updates never overwrite local changes or merge divergent histories.
Remove any old `torture` alias from your shell configuration if one still exists.

To uninstall the command, run `python3 install.py --delete --confirm`.
Both flags are required. Only the managed
`~/.local/bin/torture` launcher and its managed legacy symlink target are removed.
Unrelated files are refused; PATH entries, other commands, the checkout and custom
tests are kept. Repeating the command is safe.

Terminal output follows your locale (French for `fr_*`, English otherwise).
Use `--lang en` or `--lang fr` to override it for any run, including the
interactive menu and the plain-text report.
