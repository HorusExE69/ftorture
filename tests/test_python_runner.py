"""Run with python3 -m unittest discover -s tests -v (standard library only)."""
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from ftorture.cli import execute, normalize_efficiency_args, parser, run_lock
from ftorture.checks import CheckReport
from ftorture.language import default_language
from ftorture.projects import detect, find
from ftorture.projects.gnl import PROJECT as GNL
from ftorture.runtime import Context, Options, RunnerError

ROOT = Path(__file__).resolve().parent.parent
# a correct get_next_line: read(fd, buf, BUFFER_SIZE), one stash per fd
GNL_SOURCE = '''#include <stdlib.h>
#include <unistd.h>
#ifndef BUFFER_SIZE
# define BUFFER_SIZE 42
#endif
typedef struct s_fd { int fd; char *data; size_t len, pos; struct s_fd *next; } t_fd;
static t_fd *find(t_fd **list, int fd) {
    t_fd *s = *list;
    while (s && s->fd != fd) s = s->next;
    if (s) return s;
    if (!(s = malloc(sizeof(*s)))) return NULL;
    if (!(s->data = malloc(BUFFER_SIZE))) { free(s); return NULL; }
    s->fd = fd; s->len = 0; s->pos = 0; s->next = *list; *list = s;
    return s;
}
static void drop(t_fd **list, int fd) {
    while (*list && (*list)->fd != fd) list = &(*list)->next;
    if (*list) { t_fd *s = *list; *list = s->next; free(s->data); free(s); }
}
char *get_next_line(int fd) {
    static t_fd *list;
    t_fd *s;
    size_t n = 0, cap = 16;
    char *buf, c;
    if (fd < 0 || BUFFER_SIZE <= 0 || !(s = find(&list, fd))) return NULL;
    if (!(buf = malloc(cap))) { drop(&list, fd); return NULL; }
    for (;;) {
        if (s->pos == s->len) {
            ssize_t k = read(fd, s->data, BUFFER_SIZE);
            if (k < 0 || (k == 0 && n == 0)) { free(buf); drop(&list, fd); return NULL; }
            if (k == 0) break;
            s->len = (size_t)k; s->pos = 0;
        }
        c = s->data[s->pos++];
        if (n + 1 >= cap) {
            char *b = malloc(cap * 2);
            if (!b) { free(buf); drop(&list, fd); return NULL; }
            for (size_t i = 0; i < n; i++) b[i] = buf[i];
            free(buf); buf = b; cap *= 2;
        }
        buf[n++] = c;
        if (c == '\\n') break;
    }
    buf[n] = 0;
    return buf;
}
'''
spec = importlib.util.spec_from_file_location("ftorture_installer", ROOT / "install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


def main_options(directory: Path, *flags: str):
    """(checks, norm, valgrind, sanitize, speed) the CLI would run with."""
    from ftorture import cli
    seen = {}

    def fake_execute(ctx, project):
        o = ctx.options
        seen["options"] = (o.checks, o.norm, o.valgrind, o.sanitize, o.speed)
        seen["checks_only"] = o.checks_only
        return 0
    (directory / "libft.h").touch()
    with patch.object(cli, "execute", fake_execute):
        cli.main(["libft", str(directory), *flags])
    return seen["options"] if "-k" not in flags else (*seen["options"], seen["checks_only"])


class InstallerTests(unittest.TestCase):
    def test_python_only_installed_command_works_outside_checkout(self):
        self.assertFalse((ROOT / "torture.sh").exists())
        self.assertFalse((ROOT / "install.sh").exists())
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            target = installer.install(ROOT, home)
            elsewhere = home / "another directory"
            elsewhere.mkdir()
            result = subprocess.run([str(target), "--help"], cwd=elsewhere,
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("usage: torture", result.stdout)

    def test_uninstall_is_confirmed_idempotent_and_preserves_shell_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            target = installer.install(ROOT, home)
            (home / ".zshrc").write_text('export PATH="$HOME/.local/bin:$PATH"\n')
            env = {**os.environ, "HOME": tmp}
            for args in (("--delete",), ("--confirm",), ("--update", "--delete", "--confirm")):
                result = subprocess.run([sys.executable, str(ROOT / "install.py"), *args], env=env, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(target.exists())
            for _ in range(2):
                result = subprocess.run([sys.executable, str(ROOT / "install.py"), "--delete", "--confirm"], env=env, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(target.exists())
            self.assertIn(".local/bin", (home / ".zshrc").read_text())
            self.assertTrue(target.parent.is_dir())

    def test_uninstall_legacy_and_refuse_unrelated(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            target = home / ".local/bin/torture"
            target.parent.mkdir(parents=True)
            legacy = home / ".local/applications/torture.sh"
            legacy.parent.mkdir()
            legacy.write_text(f"#!/bin/sh\n{installer.MARKER}\n")
            target.symlink_to(legacy)
            installer.uninstall(home)
            self.assertFalse(legacy.exists())
            target.write_text("unrelated command")
            with self.assertRaises(RuntimeError):
                installer.uninstall(home)
            self.assertEqual(target.read_text(), "unrelated command")
            target.unlink()
            target.symlink_to(home / "unrelated-missing")
            with self.assertRaises(RuntimeError):
                installer.uninstall(home)
            self.assertTrue(target.is_symlink())

    def test_path_setup_preserves_content_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".bashrc").write_text("# my settings\n")
            (home / ".zshrc").write_text('export PATH="${HOME}/.local/bin:$PATH"\n')
            with patch.object(installer, "detect_shell", return_value="bash"), \
                    patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value="yes") as ask:
                installer.configure_path(home)
                installer.configure_path(home)
            ask.assert_called_once()
            content = (home / ".bashrc").read_text()
            self.assertTrue(content.startswith("# my settings\n"))
            self.assertEqual(content.count(installer.PATH_MARKER), 1)
            self.assertNotIn(installer.PATH_MARKER, (home / ".zshrc").read_text())
            self.assertFalse((home / ".config/fish/config.fish").exists())

    def test_path_setup_only_edits_current_shell(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            with patch.dict(os.environ, {"ZDOTDIR": str(home)}), \
                    patch.object(installer, "detect_shell", return_value="zsh"), \
                    patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value="y"):
                installer.configure_path(home)
                installer.configure_path(home)
            self.assertTrue((home / ".zshrc").exists())
            self.assertFalse((home / ".bashrc").exists())
            self.assertFalse((home / ".config/fish/config.fish").exists())

    def test_path_setup_decline_and_noninteractive_never_edit(self):
        for interactive in (False, True):
            with self.subTest(interactive=interactive), tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                with patch.object(installer, "detect_shell", return_value="bash"), \
                        patch("sys.stdin.isatty", return_value=interactive), patch("builtins.input", return_value="n") as ask:
                    installer.configure_path(home)
                self.assertFalse((home / ".bashrc").exists())
                self.assertEqual(ask.call_count, int(interactive))

    def test_existing_path_is_detected_without_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".bashrc").write_text('export PATH="${HOME}/.local/bin:$PATH"\n')
            with patch.object(installer, "detect_shell", return_value="bash"), patch("builtins.input") as ask:
                installer.configure_path(home)
            ask.assert_not_called()
            self.assertFalse(installer.path_configured('# export PATH="$HOME/.local/bin:$PATH"', home))
            self.assertFalse(installer.path_configured('echo "$HOME/.local/bin"', home))

    def test_shell_detection_prefers_running_shell_and_falls_back(self):
        with patch.object(installer.Path, "read_text", return_value="zsh\n"), patch.dict(os.environ, {"SHELL": "/bin/bash"}):
            self.assertEqual(installer.detect_shell(), "zsh")
        with patch.object(installer.Path, "read_text", side_effect=OSError), patch.dict(os.environ, {"SHELL": "/bin/fish"}):
            self.assertEqual(installer.detect_shell(), "fish")

    def test_alternate_shell_configuration_paths(self):
        home = Path("/example/home")
        with patch.dict(os.environ, {"ZDOTDIR": "/custom/zsh", "XDG_CONFIG_HOME": "/custom/config"}):
            self.assertEqual(installer.shell_configuration(home, "zsh")[0], Path("/custom/zsh/.zshrc"))
            self.assertEqual(installer.shell_configuration(home, "fish")[0], Path("/custom/config/fish/config.fish"))
        self.assertIsNone(installer.shell_configuration(home, "unknown"))

    def test_migrate_reinstall_and_launch(self):
        with tempfile.TemporaryDirectory(prefix="ftorture home '") as tmp:
            home = Path(tmp)
            old = home / ".local/applications/old-launcher"
            old.parent.mkdir(parents=True)
            old.write_text(f"#!/usr/bin/env python3\n{installer.MARKER}\n")
            target = home / ".local/bin/torture"
            target.parent.mkdir(parents=True)
            target.symlink_to(old)
            installer.install(ROOT, home)
            self.assertFalse(old.exists())
            self.assertFalse(target.is_symlink())
            installer.install(ROOT, home)
            result = subprocess.run([str(target), "--list-projects"], cwd=home,
                                    capture_output=True, text=True, check=True)
            self.assertIn("get_next_line", result.stdout)
            self.assertTrue(target.read_text().startswith("#!/usr/bin/env python3"))

    def test_preserve_unrelated_files_and_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            old = home / ".local/applications/old-launcher"
            old.parent.mkdir(parents=True)
            old.write_text("unrelated\n")
            target = installer.install(ROOT, home)
            self.assertEqual(old.read_text(), "unrelated\n")
            target.write_text("unrelated command\n")
            with self.assertRaises(RuntimeError):
                installer.install(ROOT, home)
            self.assertEqual(target.read_text(), "unrelated command\n")
            target.unlink()
            target.symlink_to(old)
            with self.assertRaises(RuntimeError):
                installer.install(ROOT, home)
            self.assertEqual(old.read_text(), "unrelated\n")

    def test_fresh_install_does_not_create_applications(self):
        with tempfile.TemporaryDirectory() as tmp:
            installer.install(ROOT, Path(tmp))
            self.assertFalse((Path(tmp) / ".local/applications").exists())

    def test_update_refuses_dirty_checkout_and_uses_original(self):
        with patch.object(installer.subprocess, "check_output", side_effect=[str(ROOT), "main", " M foo"]):
            with patch.object(installer.subprocess, "run") as run:
                with self.assertRaisesRegex(RuntimeError, "local changes"):
                    installer.update(ROOT)
                run.assert_not_called()
        with patch.object(installer.subprocess, "check_output", side_effect=[str(ROOT), "main", ""]):
            with patch.object(installer.subprocess, "run") as run:
                installer.update(ROOT)
                self.assertEqual(run.call_args_list[0].args[0], [
                    "git", "-C", str(ROOT), "fetch", "https://github.com/HorusExE69/ftorture.git", "main"])
                self.assertIn("--ff-only", run.call_args_list[1].args[0])


class RunnerTests(unittest.TestCase):
    def test_native_check_report(self):
        report = CheckReport()
        report.section("Files")
        report.check("KO", "README", "missing | reason\nsecond line")
        report.prototype("example", "OK", "int example(void)", "int example(void)")
        report.end_prototypes()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "checks.txt"
            report.write(path)
            self.assertEqual(path.read_text().splitlines(), [
                "S|Files", "C|KO|README|missing / reason second line",
                "P|example|OK|int example(void)|int example(void)", "PS"])
        with self.assertRaises(ValueError):
            report.check("PASS", "bad status")

    def test_cleanup_after_interruption(self):
        class InterruptedProject:
            requires_compiler = True
            custom = False
            name = "fake"
            key = "fake"
            subject = "1"
            tools = ()
            cleaned = False

            def validate(self, ctx):
                pass

            def run(self, ctx):
                raise KeyboardInterrupt

            def cleanup(self, ctx):
                self.cleaned = True

        with tempfile.TemporaryDirectory() as tmp:
            project = InterruptedProject()
            ctx = Context(Path(tmp), "fake", Options(Path(tmp), checks=False))
            with patch("ftorture.cli.shutil.which", return_value="/usr/bin/cc"):
                with self.assertRaises(KeyboardInterrupt):
                    execute(ctx, project)
            self.assertTrue(project.cleaned)

    def test_locale_precedence(self):
        with patch.dict(os.environ, {"LC_ALL": "", "LC_MESSAGES": "fr_FR.UTF-8", "LANG": "en_US"}, clear=True):
            self.assertEqual(default_language(), "fr")
        with patch.dict(os.environ, {"LC_ALL": "C", "LANG": "fr_FR"}, clear=True):
            self.assertEqual(default_language(), "en")

    def test_aliases_and_detection(self):
        self.assertEqual(find("ft_printf").key, "printf")
        self.assertEqual(find("get_next_line").key, "gnl")
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertIsNone(detect(directory))
            (directory / "libft.h").touch()
            self.assertEqual(detect(directory).key, "libft")
            # a push_swap folder often ships ft_printf.h or a libft: the Makefile decides
            (directory / "ft_printf.h").touch()
            (directory / "Makefile").write_text("NAME\t= push_swap\nall:\n")
            self.assertEqual(detect(directory).key, "push_swap")
            # the subject imposes no header: other ways to write the Makefile, no push_swap.h
            for makefile in ("NAME\t:= ./push_swap   # the binary\n", "all:\n\tcc *.c -o push_swap\n",
                             "push_swap: $(OBJ)\n\tcc $(OBJ) -o $@\n"):
                (directory / "Makefile").write_text(makefile)
                self.assertEqual(detect(directory).key, "push_swap", makefile)
            (directory / "Makefile").write_text("NAME = push_swap_viewer\n")
            self.assertNotEqual(detect(directory).key, "push_swap")
        self.assertEqual(find("ps").key, "push_swap")
        self.assertEqual(find("ps").header, "")

    def test_lock_prevents_concurrent_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            with run_lock(Path(tmp)):
                with self.assertRaises(RunnerError):
                    with run_lock(Path(tmp)):
                        self.fail("second lock succeeded")

    def test_invalid_numeric_options(self):
        for arguments in (["--timeout", "0"], ["--seed", "-1"], ["-p", "x"], ["--lang", "de"],
                          ["-t", "0"], ["-t", "101"], ["-t", "abc"], ["-e", "0"], ["-e", "101"],
                          ["--efficiency=abc"]):
            result = subprocess.run([sys.executable, str(ROOT / "torture.py"), *arguments],
                                    capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_checks_only_keeps_checks_and_memory_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            # checks + norm + valgrind + sanitizers on, not speed, checks_only
            self.assertEqual(main_options(Path(tmp), "-k"), (True, True, True, True, False, True))
            # -k --no-checks: valgrind + sanitizers alone
            self.assertEqual(main_options(Path(tmp), "-k", "--no-checks"), (False, True, True, True, False, True))

    def test_update_runs_the_installer_of_this_checkout(self):
        from ftorture import cli
        calls = []

        def fake_execv(program, argv):
            calls.append(argv)
            raise SystemExit(0)
        with patch.object(cli.os, "execv", fake_execv), self.assertRaises(SystemExit):
            cli.main(["--update"])
        self.assertEqual(calls, [[sys.executable, str(ROOT / "install.py"), "--update"]])

    def test_speed_mode_turns_off_every_slow_pass(self):
        for flag in ("-q", "--speed-mode"):
            args = parser("en").parse_intermixed_args(["libft", "/tmp", flag])
            self.assertTrue(args.speed_mode)
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertEqual(main_options(directory, "-q"), (False, False, False, False, True))
            self.assertEqual(main_options(directory), (True, True, True, True, False))

    def test_efficiency_cli_parsing_and_engine_args(self):
        cli = parser("en")
        cases = [
            (["-e", "libft", "/tmp"], "libft", "/tmp", True, None),
            (["libft", "/tmp", "-e"], "libft", "/tmp", True, None),
            (["libft", "/tmp", "-e", "60"], "libft", "/tmp", False, 60),
            (["libft", "/tmp", "--efficiency=75"], "libft", "/tmp", False, 75),
            (["libft", "/tmp", "-t", "30"], "libft", "/tmp", False, 30),
            (["-t", "30", "-e", "libft", "/tmp"], "libft", "/tmp", True, 30),
        ]
        for argv, target, directory, eff_flag, eff_target in cases:
            with self.subTest(argv=argv):
                args = cli.parse_intermixed_args(normalize_efficiency_args(argv))
                self.assertEqual(args.target, target)
                self.assertEqual(args.directory, directory)
                self.assertEqual(args.efficiency, eff_flag)
                self.assertEqual(args.efficiency_target, eff_target)
        ctx = Context(ROOT, "libft", Options(Path("/tmp"), efficiency=True, efficiency_target=35))
        engine = ctx.engine_args()
        self.assertIn("-e", engine)
        self.assertEqual(engine[engine.index("-e") + 1], "35")

    def test_gnl_pass_selection(self):
        ctx = Context(ROOT, "gnl", Options(Path("/unused"), part=2, functions="1,42"))
        self.assertEqual(GNL.passes(ctx, bonus=True), [(2, "1", "bbs1"), (2, "42", "bbs42")])
        self.assertEqual(GNL.passes(ctx, bonus=False), [])

    def test_gnl_custom_buffer_sizes_files_and_timeout(self):
        from ftorture.projects.gnl import buffer_size, file_entry
        self.assertEqual([buffer_size(t) for t in ("42", "042", "100k", "10M", "def", "0", "-1", "-5k", "x", "--1")],
                         ["42", "42", "100000", "10000000", "def", "0", "-1", "-5000", None, None])
        ctx = Context(ROOT, "gnl", Options(Path("/unused"), functions="1,77,100k,77,3000"))
        self.assertEqual(GNL.passes(ctx, bonus=True), [
            (1, "1", "bs1"), (1, "100000", "bs100000"), (1, "77", "bsc1"), (1, "3000", "bsc2"),
            (2, "1", "bbs1"), (2, "77", "bbsc1"), (2, "3000", "bbsc2")])
        with tempfile.TemporaryDirectory() as tmp:
            mine = Path(tmp) / "mine.txt"
            mine.write_text("a\nb\n")
            self.assertEqual(file_entry(str(mine), Path("/")), (str(mine.resolve()), 0))
            self.assertEqual(file_entry("64k", Path(tmp)), ("", 65536))
            self.assertEqual(file_entry("2M", Path(tmp)), ("", 2 * 1024 * 1024))
            with self.assertRaises(ValueError):
                file_entry("missing.txt", Path(tmp))
            for options in (Options(Path(tmp), functions="1,-x"), Options(Path(tmp), files=("nope.txt",)),
                            Options(Path(tmp), files=("1G",)),
                            Options(Path(tmp), functions=",".join(str(n) for n in range(11, 20)))):
                (Path(tmp) / "get_next_line.h").touch()
                with self.subTest(options=options), self.assertRaises(RunnerError):
                    GNL.validate(Context(ROOT, "gnl", options))
        # 10 s, more for a big file read with a small BUFFER_SIZE, at most 10 min
        self.assertEqual(GNL.timeout("42", 0), 10)
        self.assertGreater(GNL.timeout("1", 2 * 1024 * 1024), GNL.timeout("1000", 2 * 1024 * 1024))
        self.assertEqual(GNL.timeout("1", 256 * 1024 * 1024), 600)


@unittest.skipUnless(all(shutil.which(tool) for tool in ("cc", "make", "nm")),
                     "integration tests require Linux C build tools")
class IntegrationTests(unittest.TestCase):
    def invoke(self, *arguments, cwd=None, env=None):
        return subprocess.run([sys.executable, str(ROOT / "torture.py"), *map(str, arguments)],
                              cwd=cwd, env=env, capture_output=True, text=True, timeout=90)

    def libft_fixture(self, directory: Path, broken: bool = False):
        (directory / "libft.h").write_text("#include <stddef.h>\nsize_t ft_strlen(const char *s);\n")
        body = "(void)s; return 0;" if broken else "size_t n = 0; while (s[n]) n++; return n;"
        (directory / "ft_strlen.c").write_text(f'#include "libft.h"\nsize_t ft_strlen(const char *s) {{ {body} }}\n')
        (directory / "Makefile").write_text(
            "NAME = libft.a\nall: $(NAME)\n$(NAME): ft_strlen.o\n\tar rcs $@ $<\n"
            "ft_strlen.o: ft_strlen.c\n\tcc -Wall -Wextra -Werror -c $< -o $@\n"
            "clean:\n\trm -f ft_strlen.o\nfclean: clean\n\trm -f $(NAME)\nre: fclean all\n")

    def test_libft_good_broken_and_cleanup(self):
        for broken in (False, True):
            with self.subTest(broken=broken), tempfile.TemporaryDirectory(prefix="student space '") as tmp:
                directory = Path(tmp)
                self.libft_fixture(directory, broken)
                result = self.invoke("libft", directory, "--no-checks", "-f", "strlen", "--lang", "en", "--no-color")
                self.assertEqual(result.returncode, int(broken), result.stdout + result.stderr)
                self.assertIn("RESULT", result.stdout)
                self.assertFalse((directory / "ft_strlen.o").exists())
                self.assertFalse((directory / "libft.a").exists())  # final make fclean

    def test_libft_in_subfolders_is_detected_built_and_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "includes").mkdir()
            (directory / "srcs/string").mkdir(parents=True)
            (directory / "includes/libft.h").write_text(
                "#ifndef LIBFT_H\n# define LIBFT_H\n# include <stddef.h>\nsize_t ft_strlen(const char *s);\n#endif\n")
            (directory / "srcs/string/ft_strlen.c").write_text(
                '#include "libft.h"\nsize_t ft_strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }\n')
            (directory / "Makefile").write_text(
                "NAME = libft.a\nOBJ = srcs/string/ft_strlen.o\nall: $(NAME)\n$(NAME): $(OBJ)\n\tar rcs $@ $^\n"
                "%.o: %.c includes/libft.h\n\tcc -Wall -Wextra -Werror -Iincludes -c $< -o $@\n"
                "clean:\n\trm -f $(OBJ)\nfclean: clean\n\trm -f $(NAME)\nre: fclean all\n")
            self.assertEqual(detect(directory).key, "libft")
            result = self.invoke(directory, "--no-norm", "-f", "strlen", "--lang", "en", "--no-color")
            self.assertIn("Extra files              none", result.stdout)
            self.assertIn("libft.h self-contained", result.stdout)
            self.assertNotIn("unused", result.stdout)
            self.assertRegex(result.stdout, r"ft_strlen\s+✔|✔\s+ft_strlen")
            self.assertFalse((directory / "srcs/string/ft_strlen.o").exists())

    def test_printf_with_libft_folder(self):
        for merged in (True, False):
            with self.subTest(merged=merged), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                (directory / "libft").mkdir()
                (directory / "libft/libft.h").write_text(
                    "#ifndef LIBFT_H\n# define LIBFT_H\n# include <stddef.h>\nsize_t ft_strlen(const char *s);\n#endif\n")
                (directory / "libft/ft_strlen.c").write_text(
                    '#include "libft.h"\nsize_t ft_strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }\n')
                (directory / "libft/Makefile").write_text(
                    "NAME = libft.a\nall: $(NAME)\n$(NAME): ft_strlen.o\n\tar rcs $@ $^\n"
                    "ft_strlen.o: ft_strlen.c libft.h\n\tcc -Wall -Wextra -Werror -c $< -o $@\n"
                    "clean:\n\trm -f ft_strlen.o\nfclean: clean\n\trm -f $(NAME)\nre: fclean all\n")
                (directory / "ft_printf.h").write_text(
                    "#ifndef FT_PRINTF_H\n# define FT_PRINTF_H\n# include \"libft.h\"\nint ft_printf(const char *f, ...);\n#endif\n")
                (directory / "ft_printf.c").write_text(
                    '#include <unistd.h>\n#include "ft_printf.h"\n'
                    'int ft_printf(const char *f, ...) { return (int)write(1, f, ft_strlen(f)); }\n')
                copy = "\tcp libft/libft.a $(NAME)\n" if merged else ""
                (directory / "Makefile").write_text(
                    "NAME = libftprintf.a\nall: $(NAME)\n$(NAME): ft_printf.o\n\t$(MAKE) -C libft\n"
                    f"{copy}\tar rcs $(NAME) ft_printf.o\n"
                    "ft_printf.o: ft_printf.c ft_printf.h\n\tcc -Wall -Wextra -Werror -Ilibft -c $< -o $@\n"
                    "clean:\n\t$(MAKE) -C libft clean\n\trm -f ft_printf.o\n"
                    "fclean: clean\n\t$(MAKE) -C libft fclean\n\trm -f $(NAME)\nre: fclean all\n")
                result = self.invoke("printf", directory, "--no-norm", "-p", "1", "-f", "%%", "--lang", "en", "--no-color")
                out = result.stdout
                self.assertIn("Extra files              none", out)
                self.assertIn("External functions       only free, malloc, write", out)  # ft_strlen is allowed
                self.assertIn("ft_printf.h self-contained", out)
                self.assertNotIn("unused", out)
                if merged:
                    self.assertIn("✔ libft in the archive", out)
                else:
                    self.assertIn("✘ libft in the archive", out)
                    self.assertIn("ft_strlen", out)
                self.assertFalse((directory / "libft/libft.a").exists())  # final make fclean

    def test_results_are_reused_only_when_nothing_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            args = ("libft", directory, "--no-checks", "--no-valgrind", "--no-sanitize", "-f", "strlen",
                    "--lang", "en", "--no-color")
            first = self.invoke(*args)
            again = self.invoke(*args)
            self.assertEqual(again.returncode, first.returncode, again.stdout + again.stderr)
            self.assertIn("nothing changed since the last run", again.stdout)
            self.assertEqual(again.stdout.replace(again.stdout[again.stdout.rindex("   ▶ nothing"):], ""),
                             first.stdout)
            for extra in (("--no-cache",), ("-e",)):
                self.assertNotIn("nothing changed", self.invoke(*args, *extra).stdout)
            # a different source, even of the same size and date, runs again
            self.libft_fixture(directory, broken=True)
            changed = self.invoke(*args)
            self.assertNotIn("nothing changed", changed.stdout)
            self.assertEqual(changed.returncode, 1, changed.stdout + changed.stderr)

    def test_a_main_in_the_library_still_runs_but_fails_the_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            source = directory / "ft_strlen.c"
            source.write_text(source.read_text() + "int main(void) { return 0; }\n")
            result = self.invoke("libft", directory, "--no-norm", "--no-cache", "--no-valgrind", "--no-sanitize",
                                 "-f", "strlen", "--lang", "en", "--no-color")
            self.assertIn("5/5", result.stdout, result.stdout + result.stderr)   # tests ran
            self.assertIn("No main()", result.stdout)
            self.assertIn("main() defined in ft_strlen.o", result.stdout)
            self.assertEqual(result.returncode, 1)

    def test_checks_only_runs_no_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            result = self.invoke("libft", directory, "-k", "--no-norm", "--no-cache", "--no-valgrind",
                                 "--lang", "en", "--no-color")
            self.assertIn("-k: behaviour tests run silently", result.stdout, result.stdout + result.stderr)
            self.assertIn("CHECKS", result.stdout)
            self.assertIn("SANITIZERS", result.stdout.upper())
            self.assertNotIn("TESTS ", result.stdout)
            self.assertNotIn("Legend", result.stdout)
            self.assertNotIn("ft_strlen  ", result.stdout)        # no suite line
            self.assertRegex(result.stdout, r"\d+/\d+ checks OK")
            for clash in (("-k", "-q"), ("-k", "-e"), ("-k", "--no-checks", "--no-valgrind", "--no-sanitize")):
                self.assertEqual(self.invoke("libft", directory, *clash).returncode, 2, clash)

    def test_subject_checks_preserve_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            result = self.invoke("libft", directory, "--no-norm", "-f", "strlen", "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("README.md", result.stdout)
            self.assertIn("Legend", result.stdout)
            self.assertFalse((directory / "ft_strlen.o").exists())

    def test_build_failure_is_operational_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            (directory / "ft_strlen.c").write_text("this will not compile\n")
            result = self.invoke("libft", directory, "--no-checks")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("make.log", result.stderr)

    def test_signal_stops_build_before_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "libft.h").write_text("")
            (directory / "slow.py").write_text(
                "from pathlib import Path\nimport time\n"
                "Path('ready').touch()\ntime.sleep(30)\nPath('should-not-exist').touch()\n")
            (directory / "Makefile").write_text(
                f"all:\n\t{sys.executable} slow.py\nclean:\n\ttrue\nfclean:\n\ttouch cleaned\n")
            with subprocess.Popen([sys.executable, str(ROOT / "torture.py"), "libft", str(directory),
                                   "--no-checks"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True) as process:
                deadline = time.monotonic() + 8
                while not (directory / "ready").exists() and time.monotonic() < deadline:
                    if process.poll() is not None:
                        break
                    time.sleep(0.02)
                try:
                    self.assertTrue((directory / "ready").exists())
                    process.send_signal(signal.SIGTERM)
                    stdout, stderr = process.communicate(timeout=10)
                    self.assertEqual(process.returncode, 130, stdout + stderr)
                    self.assertTrue((directory / "cleaned").is_file())
                    self.assertFalse((directory / "should-not-exist").exists())
                finally:
                    if process.poll() is None:
                        process.kill()

    def test_directory_detection_and_french_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            result = self.invoke(directory, "--no-checks", "-f", "strlen", "--lang", "fr", "--no-color")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("RÉSULTAT", result.stdout)

    def test_printf_two_pass_stats_and_bonus_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "ft_printf.h").write_text("int ft_printf(const char *, ...);\n")
            (directory / "ft_printf.c").write_text(
                "#include <stdarg.h>\n#include <stdio.h>\n"
                "int ft_printf(const char *s, ...) { va_list a; va_start(a,s); "
                "int n = vprintf(s,a); va_end(a); return n; }\n")
            (directory / "Makefile").write_text(
                "all: libftprintf.a\nbonus: all\nlibftprintf.a: ft_printf.c\n"
                "\tcc -c ft_printf.c -o ft_printf.o\n\tar rcs $@ ft_printf.o\n"
                "clean:\n\trm -f ft_printf.o\nfclean: clean\n\trm -f libftprintf.a\n")
            for args in (("-f", "pf_d,pf_minus"), ("-p", "2", "-f", "pf_minus")):
                result = self.invoke("printf", directory, "--no-checks", "--lang", "en", "--no-color", *args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(result.stdout.count("RESULT"), 1)
                self.assertFalse((directory / "ft_printf.o").exists())

    def test_printf_failing_write_returns_minus_one(self):
        # ft_printf("abc...") writes one char at a time, with three ways to handle write()
        bodies = {
            "unchecked": "n += write(1, f, 1);",
            "probe": "n += write(1, f, 1);",            # write(1, "", 0) first: closed stdout only
            "checked": "if (write(1, f, 1) < 0) return (-1); n++;",
        }
        for kind, body in bodies.items():
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                probe = 'if (write(1, "", 0) < 0) return (-1);' if kind == "probe" else ""
                (directory / "ft_printf.h").write_text("int ft_printf(const char *f, ...);\n")
                (directory / "ft_printf.c").write_text(
                    '#include <unistd.h>\n#include "ft_printf.h"\n'
                    f"int ft_printf(const char *f, ...) {{ int n = 0; {probe} "
                    f"while (*f) {{ {body} f++; }} return (n); }}\n")
                (directory / "Makefile").write_text(
                    "NAME = libftprintf.a\nall: $(NAME)\n$(NAME): ft_printf.c\n"
                    "\tcc -Wall -Wextra -Werror -c ft_printf.c -o ft_printf.o\n\tar rcs $@ ft_printf.o\n"
                    "clean:\n\trm -f ft_printf.o\nfclean: clean\n\trm -f $(NAME)\nre: fclean all\n")
                result = self.invoke("printf", directory, "--no-checks", "--no-valgrind", "--no-sanitize",
                                     "-p", "1", "-f", "pf_write", "--lang", "en", "--no-color")
                out = result.stdout
                self.assertIn("failing write()", out)
                if kind == "unchecked":
                    self.assertEqual(result.returncode, 1, out + result.stderr)
                    self.assertIn("write() fails on the 1st call (closed stdout) : ft_printf returned", out)
                elif kind == "probe":
                    self.assertRegex(out, r"✔ ▲\s+1/2 \(1 ▲\)")
                    self.assertEqual(result.returncode, 0, out + result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, out + result.stderr)
                    self.assertRegex(out, r"✔ ✔\s+2/2")

    def test_gnl_broken_and_unknown_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "get_next_line.h").write_text("char *get_next_line(int fd);\n")
            (directory / "get_next_line.c").write_text("char *get_next_line(int fd) { (void)fd; return 0; }\n")
            (directory / "get_next_line_utils.c").write_text("")
            result = self.invoke("gnl", directory, "--no-checks", "-p", "1", "-f", "1,42", "--lang", "en")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertEqual(result.stdout.count("RESULT"), 1)
            self.assertIn("BUFFER_SIZE=42", result.stdout)
            self.assertEqual(sorted(p.name for p in directory.iterdir()), [
                "get_next_line.c", "get_next_line.h", "get_next_line_utils.c"])
            result = self.invoke("gnl", directory, "--no-checks", "-f", "nonsense")
            self.assertEqual(result.returncode, 2)

    def test_gnl_link_failure_keeps_later_passes_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "get_next_line.h").write_text("char *get_next_line(int fd);\n")
            (directory / "get_next_line.c").write_text(
                "char *get_next_line(int fd) { (void)fd; return 0; }\n"
                # a symbol the tester defines too (a main() is renamed, so it no longer clashes)
                "#if BUFFER_SIZE == 1\nint gnl_file(void) { return 0; }\n#endif\n")
            (directory / "get_next_line_utils.c").touch()
            result = self.invoke("gnl", directory, "--no-checks", "-p", "1", "-f", "1,42", "--lang", "en")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("cannot link tester", result.stdout)
            self.assertIn("BUFFER_SIZE=42", result.stdout)
            self.assertEqual(result.stdout.count("RESULT"), 1)

    def test_libft_efficiency_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.libft_fixture(directory)
            result = self.invoke("libft", directory, "--no-checks", "-f", "strlen", "-t", "40",
                                 "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("⚡", result.stdout)
            self.assertIn("40%", result.stdout)
            self.assertIn("RESULT", result.stdout)

    def test_gnl_good_mandatory_bonus(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = GNL_SOURCE
            for suffix in ("", "_bonus"):
                (directory / f"get_next_line{suffix}.h").write_text("char *get_next_line(int fd);\n")
                (directory / f"get_next_line{suffix}.c").write_text(source)
                (directory / f"get_next_line_utils{suffix}.c").write_text("")
            (directory / "README.md").write_text(
                "*This project has been created as part of the 42 curriculum by student*\n"
                "# Description\n# Instructions\n# Resources\nAlgorithm: a stash of BUFFER_SIZE bytes per fd.\n")
            args = ["gnl", str(directory), "--no-norm", "-f", "1,42", "--lang", "en", "--no-color"]
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PART 2", result.stdout)
            total = next(line for line in (ROOT / "ftorture.log").read_text().splitlines()
                                if line.startswith("TOTAL:"))
            self.assertIn("0 failed, 0 speculative, 0 missing", total)
            self.assertEqual(result.stdout.count("RESULT"), 1)
            # the King James Bible from data/ is decompressed and read by every pass
            bible = ROOT / "build/gnl/bible-kjv.txt"
            self.assertEqual(bible.read_bytes().count(b"\n"), 99594)

    def push_swap_fixture(self, directory: Path, broken: bool = False) -> None:
        shutil.copytree(ROOT / "tests/fixtures/push_swap", directory, dirs_exist_ok=True)
        if broken:
            # drop the last operation of every long output: 100 numbers stay unsorted
            (directory / "push_swap.h").write_text(
                "#ifndef PUSH_SWAP_H\n# define PUSH_SWAP_H\n"
                "# define BREAK_HERE if (na > 50 && outlen > 3) outlen -= 3;\n#endif\n")

    def test_push_swap_good_broken_and_cleanup(self):
        for broken in (False, True):
            with self.subTest(broken=broken), tempfile.TemporaryDirectory(prefix="push swap '") as tmp:
                directory = Path(tmp)
                self.push_swap_fixture(directory, broken)
                result = self.invoke("push_swap", directory, "--no-checks", "--lang", "en", "--no-color")
                self.assertEqual(result.returncode, int(broken), result.stdout + result.stderr)
                self.assertIn("PART 2 · Bonus · checker", result.stdout)
                self.assertIn("100 random", result.stdout)
                if broken:
                    self.assertIn("not sorted after", result.stdout)
                for name in ("push_swap", "checker", "push_swap.o", "checker_bonus.o"):
                    self.assertFalse((directory / name).exists(), name)  # final make fclean

    def test_push_swap_checks_and_efficiency(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.push_swap_fixture(directory)
            (directory / "notes.txt").write_text("not a submission file\n")
            result = self.invoke("push_swap", directory, "--no-norm", "-e", "-f", "perf100,checker",
                                 "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            # the fixture uses the libc (strtol, fprintf...): forbidden by the subject
            for text in ("notes.txt", "Makefile rules", "Leaks (valgrind)", "strtol (checker_bonus.o, push_swap.o)",
                         "Static globals", "EFFICIENCY", "⚡"):
                self.assertIn(text, result.stdout)

    def test_push_swap_medium_regime_over_limit_is_speculative(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.push_swap_fixture(directory)
            # 12 000 extra "ra" (24 full turns of 500: still sorted) when the list
            # is in the medium regime (0.2 <= disorder < 0.5), or always
            for always in (False, True):
                cond = "1" if always else "pairs && bad * 10 >= pairs * 2 && bad * 2 < pairs"
                (directory / "push_swap.h").write_text(
                    "#ifndef PUSH_SWAP_H\n# define PUSH_SWAP_H\n# define BREAK_HERE if (na == 500 && (" + cond
                    + ")) for (int r = 0; r < 12000; r++) outlen += (size_t)sprintf(out + outlen, \"ra\\n\");\n#endif\n")
                result = self.invoke("push_swap", directory, "--no-checks", "-p", "1", "-f", "perf500", "-v",
                                     "--lang", "en", "--no-color")
                with self.subTest(always=always):
                    self.assertEqual(result.returncode, int(always), result.stdout + result.stderr)
                    if not always:
                        self.assertIn("the subject's medium regime", result.stdout)

    def test_push_swap_official_checker_confirms_sorts(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "ps"
            self.push_swap_fixture(directory)
            fake = Path(tmp) / "checker_linux"
            # answers OK to the probe only, KO to every real sort
            fake.write_text("#!/bin/sh\ncat >/dev/null\n[ \"$*\" = \"2 1\" ] && echo OK || echo KO\n")
            result = self.invoke("push_swap", directory, "--no-checks", "-p", "1", "-f", "perf100", "-v",
                                 "--checker", fake, "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("official checker: " + str(fake), result.stdout)
            self.assertIn("checker_linux (the official checker) answers KO", result.stdout)
            self.assertEqual(fake.stat().st_mode & 0o111, 0)  # the original is left as it is
            result = self.invoke("push_swap", directory, "--no-checks", "--checker", Path(tmp) / "nope")
            self.assertEqual(result.returncode, 2)

    def test_push_swap_without_push_swap_h(self):
        from ftorture import ui
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.push_swap_fixture(directory)
            for path in [directory / "Makefile", *directory.glob("*.c")]:
                path.write_text(path.read_text().replace("push_swap.h", "ps_core.h"))
            (directory / "push_swap.h").rename(directory / "ps_core.h")
            self.assertEqual(detect(directory).key, "push_swap")
            # the menu accepts the folder (it used to say "no push_swap.h")
            with patch.object(ui, "path_input", lambda terminal, default: str(directory)), \
                    patch.object(ui.Terminal, "heading", lambda *a, **k: None):
                self.assertEqual(ui.choose_path(ui.Terminal("en", True), find("ps")), directory.resolve())
            result = self.invoke(str(directory), "--no-checks", "-p", "1", "-f", "simple", "--lang", "en",
                                 "--no-color")
            self.assertNotIn("push_swap.h", result.stderr)
            self.assertIn("project push_swap", result.stdout, result.stdout + result.stderr)

    def test_push_swap_without_bonus_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.push_swap_fixture(directory)
            makefile = directory / "Makefile"
            makefile.write_text(makefile.read_text().replace("bonus: checker\n", "").replace(" bonus ", " "))
            result = self.invoke("push_swap", directory, "--no-checks", "-f", "errors", "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("PART 2", result.stdout)
            self.assertIn("Bonus not tested: no bonus rule.", result.stdout)

    def test_gnl_read_size_must_be_buffer_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "get_next_line.h").write_text("#ifndef BUFFER_SIZE\n# define BUFFER_SIZE 42\n#endif\n"
                                                       "char *get_next_line(int fd);\n")
            (directory / "get_next_line.c").write_text(GNL_SOURCE.replace(
                "read(fd, s->data, BUFFER_SIZE)", "read(fd, s->data, BUFFER_SIZE > 3 ? 3 : BUFFER_SIZE)"))
            (directory / "get_next_line_utils.c").write_text("")
            result = self.invoke("gnl", directory, "--no-checks", "--no-valgrind", "--no-sanitize", "-p", "1",
                                 "-f", "1,42,def", "--lang", "en", "--no-color")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("read() called with a size of 3 instead of BUFFER_SIZE=42", result.stdout)
            # without -D: the default of the header
            self.assertIn("read() called with a size of 3 instead of BUFFER_SIZE=42 (default)", result.stdout)
            self.assertNotIn("instead of BUFFER_SIZE=1", result.stdout)    # 1 <= 3: right size

    def test_gnl_negative_buffer_size(self):
        from ftorture.projects.gnl import suite_key
        self.assertEqual([suite_key(size) for size in ("42", "def", "0", "-1")], ["bs42", "bsdef", "bs0", "bsm1"])
        for guarded in (True, False):
            with self.subTest(guarded=guarded), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                (directory / "get_next_line.h").write_text("char *get_next_line(int fd);\n")
                source = GNL_SOURCE if guarded else GNL_SOURCE.replace(
                    "if (fd < 0 || BUFFER_SIZE <= 0 ||", "if (BUFFER_SIZE <= 0) { char *x = malloc(2); "
                    "if (x) { x[0] = 'a'; x[1] = 0; } return x; }\n    if (fd < 0 ||")
                (directory / "get_next_line.c").write_text(source)
                (directory / "get_next_line_utils.c").write_text("")
                args = ("gnl", directory, "--no-checks", "--no-valgrind", "--no-sanitize", "-p", "1",
                        "-f=-1,-42", "--lang", "en", "--no-color")
                result = self.invoke(*args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)   # ▲ at most
                self.assertIn("BUFFER_SIZE=-1", result.stdout)
                self.assertIn("BUFFER_SIZE=-42", result.stdout)
                self.assertNotIn("Unknown BUFFER_SIZE", result.stdout + result.stderr)
                strict = self.invoke(*args, "-s")
                self.assertEqual(strict.returncode, 0 if guarded else 1, strict.stdout + strict.stderr)

    def test_gnl_custom_size_and_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "gnl"
            directory.mkdir()
            (directory / "get_next_line.h").write_text("char *get_next_line(int fd);\n")
            (directory / "get_next_line.c").write_text(GNL_SOURCE)
            (directory / "get_next_line_utils.c").write_text("")
            mine = Path(tmp) / "my notes.txt"
            mine.write_text("first\n\nthird line\nno newline")
            result = self.invoke("gnl", directory, "--no-checks", "-f", "77", "--file", f"{mine},3k",
                                 "--lang", "en", "--no-color", "-v")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("BUFFER_SIZE=77", result.stdout)
            self.assertIn("2/2", result.stdout)  # only the two --file tests
            total = next(line for line in (ROOT / "ftorture.log").read_text().splitlines()
                         if line.startswith("TOTAL:"))
            self.assertIn("2 ok, 0 failed", total)
            (directory / "get_next_line.c").write_text(GNL_SOURCE.replace("buf[n++] = c;", "if (c != 'o') buf[n++] = c;"))
            result = self.invoke("gnl", directory, "--no-checks", "-f", "77", "--file", str(mine),
                                 "--lang", "en", "--no-color", "-v")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("your file: my notes.txt", result.stdout)


if __name__ == "__main__":
    unittest.main()
