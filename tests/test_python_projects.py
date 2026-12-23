"""Unit and integration tests for the Python test framework (py00, py01)."""
from pathlib import Path
import shutil
import tempfile
import unittest

from ftorture.cli import main
from ftorture.projects import detect, find


GOOD_PY00 = {
    "ex0/ft_hello_garden.py": (
        "def ft_hello_garden() -> None:\n"
        "    print(\"Hello, Garden Community!\")\n"
    ),
    "ex1/ft_garden_name.py": (
        "def ft_garden_name() -> None:\n"
        "    name = input(\"Enter garden name: \")\n"
        "    print(f\"Garden: {name}\")\n"
        "    print(\"Status: Growing well!\")\n"
    ),
    "ex2/ft_plot_area.py": (
        "def ft_plot_area() -> None:\n"
        "    length = int(input(\"Enter length: \"))\n"
        "    width = int(input(\"Enter width: \"))\n"
        "    print(f\"Plot area: {length * width}\")\n"
    ),
    "ex3/ft_harvest_total.py": (
        "def ft_harvest_total() -> None:\n"
        "    total = (\n"
        "        int(input(\"Day 1 harvest: \"))\n"
        "        + int(input(\"Day 2 harvest: \"))\n"
        "        + int(input(\"Day 3 harvest: \"))\n"
        "    )\n"
        "    print(f\"Total harvest: {total}\")\n"
    ),
    "ex4/ft_plant_age.py": (
        "def ft_plant_age() -> None:\n"
        "    age = int(input(\"Enter plant age in days: \"))\n"
        "    if age > 60:\n"
        "        print(\"Plant is ready to harvest!\")\n"
        "    else:\n"
        "        print(\"Plant needs more time to grow.\")\n"
    ),
    "ex5/ft_water_reminder.py": (
        "def ft_water_reminder() -> None:\n"
        "    days = int(input(\"Days since last watering: \"))\n"
        "    if days > 2:\n"
        "        print(\"Water the plants!\")\n"
        "    else:\n"
        "        print(\"Plants are fine\")\n"
    ),
    "ex6/ft_count_harvest_iterative.py": (
        "def ft_count_harvest_iterative() -> None:\n"
        "    days = int(input(\"Days until harvest: \"))\n"
        "    for day in range(1, days + 1):\n"
        "        print(f\"Day {day}\")\n"
        "    print(\"Harvest time!\")\n"
    ),
    "ex6/ft_count_harvest_recursive.py": (
        "def ft_count_harvest_recursive() -> None:\n"
        "    days = int(input(\"Days until harvest: \"))\n"
        "\n"
        "    def count(current: int) -> None:\n"
        "        if current > days:\n"
        "            print(\"Harvest time!\")\n"
        "            return\n"
        "        print(f\"Day {current}\")\n"
        "        count(current + 1)\n"
        "\n"
        "    count(1)\n"
    ),
    "ex7/ft_seed_inventory.py": (
        "def ft_seed_inventory(seed_type: str, quantity: int, unit: str) -> None:\n"
        "    label = seed_type.capitalize()\n"
        "    if unit == \"packets\":\n"
        "        print(f\"{label} seeds: {quantity} packets available\")\n"
        "    elif unit == \"grams\":\n"
        "        print(f\"{label} seeds: {quantity} grams total\")\n"
        "    elif unit == \"area\":\n"
        "        print(f\"{label} seeds: covers {quantity} square meters\")\n"
        "    else:\n"
        "        print(\"Unknown unit type\")\n"
    ),
}


GOOD_PY01 = {
    "ex0/ft_garden_intro.py": (
        "if __name__ == \"__main__\":\n"
        "    name: str = \"Rose\"\n"
        "    height: int = 25\n"
        "    age: int = 30\n"
        "    print(\"=== Welcome to My Garden ===\")\n"
        "    print(f\"Plant: {name}\")\n"
        "    print(f\"Height: {height}cm\")\n"
        "    print(f\"Age: {age} days\")\n"
        "    print(\"=== End of Program ===\")\n"
    ),
    "ex1/ft_garden_data.py": (
        "class Plant:\n"
        "    def __init__(self, name: str, height: int, age: int) -> None:\n"
        "        self.name = name\n"
        "        self.height = height\n"
        "        self.age = age\n"
        "\n"
        "    def show(self) -> None:\n"
        "        print(f\"{self.name}: {self.height}cm, {self.age} days old\")\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    for plant in (\n"
        "        Plant(\"Rose\", 25, 30),\n"
        "        Plant(\"Sunflower\", 80, 45),\n"
        "        Plant(\"Cactus\", 15, 120),\n"
        "    ):\n"
        "        plant.show()\n"
    ),
    "ex2/ft_plant_growth.py": (
        "class Plant:\n"
        "    def __init__(self, name: str, height: float, days: int) -> None:\n"
        "        self.name = name\n"
        "        self.height = height\n"
        "        self.days = days\n"
        "\n"
        "    def grow(self) -> None:\n"
        "        self.height = round(self.height + 0.8, 1)\n"
        "\n"
        "    def age(self) -> None:\n"
        "        self.days += 1\n"
        "\n"
        "    def show(self) -> None:\n"
        "        print(f\"{self.name}: {self.height}cm, {self.days} days old\")\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    rose = Plant(\"Rose\", 25.0, 30)\n"
        "    for day in range(1, 8):\n"
        "        rose.grow()\n"
        "        rose.age()\n"
        "        print(f\"Day {day}\")\n"
        "        rose.show()\n"
    ),
    "ex3/ft_plant_factory.py": (
        "class Plant:\n"
        "    def __init__(self, name: str, height: float, days: int) -> None:\n"
        "        self.name = name\n"
        "        self.height = height\n"
        "        self.days = days\n"
        "\n"
        "    def show(self) -> None:\n"
        "        print(f\"{self.name}: {self.height}cm, {self.days} days old\")\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    for plant in (\n"
        "        Plant(\"Rose\", 25.0, 30),\n"
        "        Plant(\"Oak\", 200.0, 365),\n"
        "        Plant(\"Cactus\", 5.0, 90),\n"
        "        Plant(\"Sunflower\", 80.0, 45),\n"
        "        Plant(\"Fern\", 15.0, 120),\n"
        "    ):\n"
        "        plant.show()\n"
    ),
    "ex4/ft_garden_security.py": (
        "class Plant:\n"
        "    def __init__(self, name: str, height: float, age: int) -> None:\n"
        "        self.name = name\n"
        "        self._height = height if height >= 0 else 0.0\n"
        "        self._age = age if age >= 0 else 0\n"
        "\n"
        "    def set_height(self, height: float) -> None:\n"
        "        if height < 0:\n"
        "            print(\"Error: negative height\")\n"
        "            return\n"
        "        self._height = height\n"
        "\n"
        "    def set_age(self, age: int) -> None:\n"
        "        if age < 0:\n"
        "            print(\"Error: negative age\")\n"
        "            return\n"
        "        self._age = age\n"
        "\n"
        "    def get_height(self) -> float:\n"
        "        return self._height\n"
        "\n"
        "    def get_age(self) -> int:\n"
        "        return self._age\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    print(\"=== Garden Security System ===\")\n"
        "    rose = Plant(\"Rose\", 15.0, 10)\n"
        "    rose.set_height(25)\n"
        "    rose.set_height(-5)\n"
        "    print(rose.get_height(), rose.get_age())\n"
    ),
    "ex5/ft_plant_types.py": (
        "class Plant:\n"
        "    def __init__(self, name: str, height: float, age: int) -> None:\n"
        "        self.name = name\n"
        "        self.height = height\n"
        "        self.age = age\n"
        "\n"
        "    def show(self) -> None:\n"
        "        print(f\"{self.name}: {self.height}cm, {self.age} days old\")\n"
        "\n"
        "\n"
        "class Flower(Plant):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, color: str\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age)\n"
        "        self.color = color\n"
        "\n"
        "    def bloom(self) -> None:\n"
        "        print(f\"{self.name} is blooming\")\n"
        "\n"
        "\n"
        "class Tree(Plant):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, trunk: float\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age)\n"
        "        self.trunk_diameter = trunk\n"
        "\n"
        "    def produce_shade(self) -> None:\n"
        "        print(f\"{self.name} produces shade\")\n"
        "\n"
        "\n"
        "class Vegetable(Plant):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, season: str\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age)\n"
        "        self.harvest_season = season\n"
        "        self.nutritional_value = 0\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    f = Flower(\"Rose\", 15.0, 10, \"red\")\n"
        "    t = Tree(\"Oak\", 200.0, 365, 5.0)\n"
        "    v = Vegetable(\"Tomato\", 5.0, 10, \"April\")\n"
        "    f.show()\n"
        "    f.bloom()\n"
        "    t.show()\n"
        "    t.produce_shade()\n"
        "    v.show()\n"
    ),
    "ex6/ft_garden_analytics.py": (
        "class Plant:\n"
        "    class Stats:\n"
        "        def __init__(self) -> None:\n"
        "            self._grow = 0\n"
        "            self._age = 0\n"
        "            self._show = 0\n"
        "\n"
        "    def __init__(self, name: str, height: float, age: int) -> None:\n"
        "        self.name = name\n"
        "        self.height = height\n"
        "        self.age = age\n"
        "        self.stats = self.Stats()\n"
        "\n"
        "    @staticmethod\n"
        "    def is_older_than_year(days: int) -> bool:\n"
        "        return days > 365\n"
        "\n"
        "    @classmethod\n"
        "    def anonymous(cls) -> \"Plant\":\n"
        "        return cls(\"Unknown plant\", 0.0, 0)\n"
        "\n"
        "\n"
        "class Flower(Plant):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, color: str\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age)\n"
        "        self.color = color\n"
        "\n"
        "\n"
        "class Tree(Plant):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, trunk: float\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age)\n"
        "        self.trunk = trunk\n"
        "\n"
        "\n"
        "class Seed(Flower):\n"
        "    def __init__(\n"
        "        self, name: str, height: float, age: int, color: str, seeds: int\n"
        "    ) -> None:\n"
        "        super().__init__(name, height, age, color)\n"
        "        self.seeds = seeds\n"
        "\n"
        "\n"
        "def display_stats(plant: Plant) -> None:\n"
        "    print(f\"Stats for {plant.name}\")\n"
        "\n"
        "\n"
        "if __name__ == \"__main__\":\n"
        "    print(\"=== Garden statistics ===\")\n"
        "    print(Plant.is_older_than_year(30))\n"
        "    print(Plant.is_older_than_year(400))\n"
        "    s = Seed(\"Sunflower\", 80.0, 45, \"yellow\", 42)\n"
        "    a = Plant.anonymous()\n"
        "    display_stats(s)\n"
        "    display_stats(a)\n"
    ),
}


def write_tree(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class PythonProjectsTests(unittest.TestCase):
    def test_registry_lookup_and_autodetection(self):
        self.assertEqual(find("py00").key, "py00")
        self.assertEqual(find("python-module-00").key, "py00")
        self.assertEqual(find("py01").key, "py01")
        self.assertEqual(find("python-module-01").key, "py01")
        with tempfile.TemporaryDirectory() as tmp:
            p0 = Path(tmp) / "m0"
            p1 = Path(tmp) / "m1"
            write_tree(p0, {"ex0/ft_hello_garden.py": GOOD_PY00["ex0/ft_hello_garden.py"]})
            write_tree(p1, {"ex0/ft_garden_intro.py": GOOD_PY01["ex0/ft_garden_intro.py"]})
            self.assertEqual(detect(p0).key, "py00")
            self.assertEqual(detect(p1).key, "py01")

    def test_py00_good_submission_passes_and_leaves_no_pycache(self):
        with tempfile.TemporaryDirectory(prefix="py00 good ") as tmp:
            root = Path(tmp)
            write_tree(root, GOOD_PY00)
            status = main([str(root), "--lang", "en", "--no-color"])
            self.assertEqual(status, 0)
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_py00_filters_chill_and_failure_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            broken = dict(GOOD_PY00)
            broken["ex0/ft_hello_garden.py"] = "def ft_hello_garden():\n    print('Wrong')\n"
            broken["extra.txt"] = "leftover\n"
            write_tree(root, broken)
            # Filtered to ex7 passes tests, but extra.txt makes checks KO
            self.assertEqual(main(["py00", str(root), "-f", "ex7", "--no-color"]), 1)
            # Chill mode downgrades extra.txt KO to warning -> exit 0
            self.assertEqual(main(["py00", str(root), "-f", "ex7", "-c", "--no-color"]), 0)
            # Strict + chill makes warning fail again
            self.assertEqual(main(["py00", str(root), "-f", "ex7", "-c", "-s", "--no-color"]), 1)
            # ex0 fails behavioral test even without checks
            self.assertEqual(main(["py00", str(root), "-f", "ex0", "--no-checks", "-v", "--no-color"]), 1)
            # Unknown filter is operational error
            self.assertEqual(main(["py00", str(root), "-f", "nonexistent", "--no-color"]), 2)

    def test_py00_detects_top_level_code_and_unauthorized_builtin(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            broken = dict(GOOD_PY00)
            broken["ex0/ft_hello_garden.py"] = (
                "def ft_hello_garden() -> None:\n"
                "    print(len('hi'))\n"
                "\n"
                "if __name__ == '__main__':\n"
                "    ft_hello_garden()\n"
            )
            write_tree(root, broken)
            self.assertEqual(main(["py00", str(root), "-f", "ex0", "--no-norm", "--no-color"]), 1)

    def test_py01_good_submission_passes(self):
        with tempfile.TemporaryDirectory(prefix="py01 good ") as tmp:
            root = Path(tmp)
            write_tree(root, GOOD_PY01)
            status = main([str(root), "--lang", "fr", "--no-color"])
            self.assertEqual(status, 0)
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_py01_detects_mangling_and_missing_annotations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            broken = dict(GOOD_PY01)
            broken["ex4/ft_garden_security.py"] = (
                "class Plant:\n"
                "    def __init__(self, name, height, age):\n"
                "        self.__height = height\n"
                "        self.__age = age\n"
                "    def set_height(self, h): self.__height = h\n"
                "    def set_age(self, a): self.__age = a\n"
                "    def get_height(self): return self.__height\n"
                "    def get_age(self): return self.__age\n"
            )
            write_tree(root, broken)
            self.assertEqual(main(["py01", str(root), "-f", "ex4", "--no-checks", "--no-color"]), 1)

    def test_repro_rejected_for_python_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tree(root, {"ex0/ft_hello_garden.py": GOOD_PY00["ex0/ft_hello_garden.py"]})
            self.assertEqual(main(["py00", str(root), "--repro", "t_part1.c#0", "--no-color"]), 2)


class StrictTypingTests(unittest.TestCase):
    def test_every_function_typed_and_generics_parametrized(self):
        import ast
        from ftorture.subject.python import annotation_issues
        source = (
            "def ok(a: int, *b: str, **c: float) -> list[int]:\n"
            "    def inner(x: int) -> int:\n        return x\n    return [inner(a)]\n"
            "def bare(a: list, b: dict[str, int]) -> dict:\n    return {}\n"
            "def untyped(a, b: int):\n    pass\n"
            "class A:\n    def m(self, n) -> None:\n        pass\n"
            "values: list = []\n"
            "good: dict[str, list[int]] = {}\n"
        )
        issues = annotation_issues("ex0/f.py", ast.parse(source))
        text = "\n".join(issues)
        self.assertNotIn("ok()", text)
        self.assertNotIn("inner()", text)
        self.assertIn("bare(): list without its type parameters", text)
        self.assertIn("bare(): dict without its type parameters", text)
        self.assertIn("untyped() untyped param(s): a", text)
        self.assertIn("untyped() missing return type", text)
        self.assertIn("m() untyped param(s): n", text)
        self.assertIn("ex0/f.py:12 list without its type parameters", text)
        self.assertNotIn(":13", text)

    def test_mypy_runs_in_strict_mode(self):
        import inspect
        from ftorture.subject import python
        source = inspect.getsource(python.check_mypy)
        self.assertEqual(source.count('"--strict"'), 2)


PY02 = Path(__file__).resolve().parent / "fixtures" / "py02"


class UncalledFunctionTests(unittest.TestCase):
    """f"{test}" prints <function test at 0x...>: nothing crashes, so only a check sees it."""

    def test_functions_and_methods_printed_without_parentheses(self):
        import ast
        from ftorture.subject.python import uncalled_functions
        source = (
            "def test() -> str:\n    return 'x'\n\n\n"
            "class A:\n"
            "    @property\n    def name(self) -> str:\n        return 'n'\n\n"
            "    def describe(self) -> str:\n        return 'a'\n\n"
            "    def show(self) -> None:\n"
            "        print(f'{self.name} {self.describe()}')\n"     # fine
            "        print(f'{self.describe}')\n\n\n"             # line 15
            "print(f'Ceci est un {test}')\n"                        # line 18
            "print(f'Ceci est un {test()}')\n"
            "print(test)\n"                                         # line 20
            "print('%s' % test, '{}'.format(test))\n"               # line 21 (twice)
            "print(len([test]))\n"                                  # fine: not shown
        )
        lines = [issue.split(":")[1].split()[0] for issue in uncalled_functions("f.py", ast.parse(source))]
        self.assertEqual(lines, ["15", "18", "20", "21", "21"])
        # a name reused as a variable is left alone
        self.assertEqual(uncalled_functions("g.py", ast.parse(
            "def f() -> int:\n    return 1\n\n\nf = 3\nprint(f'{f}')\n")), [])

    def test_the_check_fails_a_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(FIXTURES / "py03", root / "m")
            path = next((root / "m").rglob("ft_command_quest.py"))
            path.write_text(path.read_text() + "\n\ndef extra() -> str:\n    return 'x'\n\n\n"
                            "print(f'{extra}')\n")
            self.assertEqual(main(["py03", str(root / "m"), "-f", "ex0", "--lang", "en", "--no-color",
                                   "--no-cache"]), 1)


class Py02Tests(unittest.TestCase):
    """python-module-02 (Garden Guardian v3.0): a correct solution passes,
    each kind of mistake the subject describes is caught."""

    def copy(self, tmp: str, **changes: str) -> Path:
        import shutil
        root = Path(tmp) / "m02"
        shutil.copytree(PY02, root)
        for rel, content in changes.items():
            (root / rel.replace("__", "/")).write_text(content, encoding="utf-8")
        return root

    def test_registry_and_detection(self):
        self.assertEqual(find("py02").key, "py02")
        self.assertEqual(find("python-module-02").key, "py02")
        self.assertEqual(detect(PY02).key, "py02")

    def test_good_submission_passes_with_the_expected_mypy_error(self):
        # ex2 keeps "abc" + 1 on purpose: mypy --strict reports it, ftorture accepts it
        with tempfile.TemporaryDirectory(prefix="py02 good ") as tmp:
            root = self.copy(tmp)
            self.assertEqual(main(["py02", str(root), "--lang", "en", "--no-color", "--no-cache"]), 0)
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_each_subject_mistake_is_caught(self):
        good = {rel: (PY02 / rel).read_text() for rel in (
            "ex1/ft_raise_exception.py", "ex2/ft_different_errors.py", "ex3/ft_custom_errors.py",
            "ex4/ft_finally_block.py")}
        cases = {
            "ex1": {"ex1__ft_raise_exception.py": good["ex1/ft_raise_exception.py"].replace(
                "temperature > 40", "temperature >= 40")},                       # 40 is allowed
            "ex2": {"ex2__ft_different_errors.py": good["ex2/ft_different_errors.py"].replace(
                'print("abc" + 1)', "pass")},                                    # no TypeError
            "ex3": {"ex3__ft_custom_errors.py": good["ex3/ft_custom_errors.py"].replace(
                "class PlantError(GardenError):", "class PlantError(Exception):")},
            "ex4": {"ex4__ft_finally_block.py": good["ex4/ft_finally_block.py"].replace(
                "    finally:\n        print(\"Closing watering system\")\n", "    print(\"Closing watering system\")\n")},
        }
        for exercise, change in cases.items():
            with self.subTest(exercise=exercise), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, **change)
                self.assertEqual(main(["py02", str(root), "-f", exercise, "--no-checks", "--no-color",
                                       "--no-cache"]), 1)

    def test_wrong_file_name_and_untyped_code_fail_the_checks(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp)
            (root / "ex1/ft_raise_exception.py").rename(root / "ex1/ft_raise_exeption.py")
            self.assertEqual(main(["py02", str(root), "-f", "ex0", "--no-color", "--no-cache"]), 1)
        if shutil.which("mypy"):
            with tempfile.TemporaryDirectory() as tmp:
                untyped = (PY02 / "ex2/ft_different_errors.py").read_text().replace(
                    "def garden_operations(operation_number: int) -> None:", "def garden_operations(operation_number):")
                root = self.copy(tmp, **{"ex2__ft_different_errors.py": untyped})
                self.assertEqual(main(["py02", str(root), "-f", "ex0", "--no-color", "--no-cache"]), 1)


PY03 = Path(__file__).resolve().parent / "fixtures" / "py03"


class Py03Tests(unittest.TestCase):
    """python-module-03 (Data Quest v3.1): a correct solution passes, each
    collection mistake is caught."""

    def copy(self, tmp: str, **changes: str) -> Path:
        import shutil
        root = Path(tmp) / "m03"
        shutil.copytree(PY03, root)
        for rel, content in changes.items():
            (root / rel.replace("__", "/")).write_text(content, encoding="utf-8")
        return root

    def test_registry_and_detection(self):
        self.assertEqual(find("py03").key, "py03")
        self.assertEqual(find("python-module-03").key, "py03")
        self.assertEqual(detect(PY03).key, "py03")

    def test_good_submission_passes(self):
        with tempfile.TemporaryDirectory(prefix="py03 good ") as tmp:
            root = self.copy(tmp)
            self.assertEqual(main(["py03", str(root), "--lang", "en", "--no-color", "--no-cache"]), 0)
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_each_subject_mistake_is_caught(self):
        def mutate(rel: str, old: str, new: str) -> dict[str, str]:
            text = (PY03 / rel).read_text()
            self.assertIn(old, text)
            return {rel.replace("/", "__"): text.replace(old, new)}
        cases = {
            # the program name printed again as an argument
            "ex0": mutate("ex0/ft_command_quest.py", "arguments = sys.argv[1:]", "arguments = sys.argv"),
            "ex1": mutate("ex1/ft_score_analytics.py", "{max(scores) - min(scores)}", "{max(scores)}"),
            # a list instead of a tuple
            "ex2": mutate("ex2/ft_coordinate_system.py", "return (first, second, third)",
                          "return [first, second, third]  # type: ignore"),
            # a list instead of a set
            "ex3": mutate("ex3/ft_achievement_tracker.py", "return set(random.sample(ACHIEVEMENTS, count))",
                          "return random.sample(ACHIEVEMENTS, count)  # type: ignore"),
            # a tie must keep the first item of the command line
            "ex4": mutate("ex4/ft_inventory_system.py", "inventory[name] > inventory[most]",
                          "inventory[name] >= inventory[most]"),
            "ex5": mutate("ex5/ft_data_stream.py", "range(1000)", "range(999)"),
            # the score dict must use the capitalized names
            "ex6": mutate("ex6/ft_data_alchemist.py", "for name in capitalized}", "for name in players}"),
        }
        for exercise, change in cases.items():
            with self.subTest(exercise=exercise), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, **change)
                self.assertEqual(main(["py03", str(root), "-f", exercise, "--no-checks", "--no-color",
                                       "--no-cache"]), 1)

    def test_rejected_valid_line_is_reported_not_a_timeout(self):
        from ftorture.projects.py03 import SUITES
        from ftorture.runtime import Context, Options
        bad = (PY03 / "ex2/ft_coordinate_system.py").read_text().replace(
            "first = float(x)", "first = float(x) if x.isdigit() else float('x')")
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp, **{"ex2__ft_coordinate_system.py": bad})
            ctx = Context(Path(__file__).resolve().parents[1], "py03", Options(directory=root, lang="en"))
            case = next(c for c in SUITES[2].cases if c.name_en == "subject session")
            outcome = case.runner(ctx, root, 5)
            self.assertFalse(outcome.ok)
            self.assertFalse(outcome.timed_out)
            self.assertIn("valid line was rejected", outcome.detail)

    def test_unauthorized_builtin_fails_the_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = (PY03 / "ex0/ft_command_quest.py").read_text().replace(
                "for argument in arguments:", "for argument in list(map(str, arguments)):")
            root = self.copy(tmp, **{"ex0__ft_command_quest.py": text})
            self.assertEqual(main(["py03", str(root), "-f", "ex0", "--no-color", "--no-cache"]), 1)


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class Py04Py05Tests(unittest.TestCase):
    """python-module-04 (Data Archivist) and -05 (Code Nexus): the reference
    solutions pass, each mistake is caught."""

    def copy(self, tmp: str, key: str, **changes: tuple[str, str]) -> Path:
        import shutil
        root = Path(tmp) / key
        shutil.copytree(FIXTURES / key, root)
        for rel, (old, new) in changes.items():
            path = root / rel.replace("__", "/", 1)
            text = path.read_text()
            self.assertIn(old, text, rel)
            path.write_text(text.replace(old, new))
        return root

    def test_registry_and_detection(self):
        for key, name in (("py04", "python-module-04"), ("py05", "python-module-05"),
                          ("py06b", "python-module-06b")):
            self.assertEqual(find(key).key, key)
            self.assertEqual(find(name).key, key)
        self.assertEqual(detect(FIXTURES / "py04").key, "py04")
        # Code Nexus v1.0 (root files + ex3/ ex4/) is python-module-06b
        self.assertEqual(detect(FIXTURES / "py05").key, "py06b")

    def test_robustness_warnings(self):
        cases = {
            "raw IndexError": ("ex0", {"data_processor.py": ('            raise IndexError("no data left on this '
                                                             'processor")\n', "            pass\n")}),
            "unquoted CSV": ("ex2", {"data_pipeline.py": ("_cell(value) for", "value for")}),
        }
        for name, (exercise, change) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, "py05", **change)
                args = ["py06b", str(root), "-f", exercise, "--no-checks", "--no-color", "--no-cache"]
                self.assertEqual(main(args), 0)                 # a ▲ only
                self.assertEqual(main([*args, "-s"]), 1)        # counted with -s

    def test_good_submissions_pass(self):
        for key in ("py04", "py05"):
            with self.subTest(key=key), tempfile.TemporaryDirectory(prefix=f"{key} good ") as tmp:
                root = self.copy(tmp, key)
                self.assertEqual(main([key, str(root), "--lang", "en", "--no-color", "--no-cache"]), 0)
                self.assertEqual(sorted(p.name for p in root.rglob("*.txt")), [])   # nothing written there

    def test_each_mistake_is_caught(self):
        cases = {
            ("py04", "ex0"): {"ex0__ft_ancient_text.py": (
                'print(content, end="" if content.endswith("\\n") else "\\n")', "print(content[:10])")},
            ("py04", "ex1"): {"ex1__ft_archive_creation.py": ('line + "#\\n"', 'line + "\\n"')},
            ("py04", "ex2"): {"ex2__ft_stream_management.py": (
                'sys.stderr.write(f"[STDERR] {message}\\n")', 'print(f"[STDERR] {message}")')},
            ("py04", "ex3"): {"ex3__ft_vault_security.py": ("return (False, str(error))",
                                                            "return (True, str(error))")},
            ("py05", "ex0"): {"data_processor.py": ("return self._items.pop(0)", "return self._items.pop()")},
            ("py05", "ex2"): {"data_pipeline.py": ("""f'"item_{rank}": "{text}"'""", """f'item_{rank}: "{text}"'""")},
            ("py05", "ex3"): {"ex3____init__.py": ('__all__ = [', 'from .creature import Flameling  # noqa\n__all__ = [')},
            ("py05", "ex4"): {"ex4__strategy.py": ('raise StrategyError(f"Invalid Creature',
                                                   'raise ValueError(f"Invalid Creature')},
        }
        for (key, exercise), change in cases.items():
            with self.subTest(key=key, exercise=exercise), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, key, **change)
                self.assertEqual(main([key, str(root), "-f", exercise, "--no-checks", "--no-color", "--no-cache"]),
                                 1)

    def test_with_before_ex3_and_input_in_ex2_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp, "py04", **{"ex2__ft_stream_management.py": (
                "return sys.stdin.readline().strip()", "return input().strip()")})
            self.assertEqual(main(["py04", str(root), "-f", "ex2", "--no-checks", "--no-color", "--no-cache"]), 1)

    def test_py05_folder_layout_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp, "py05")
            for index, name in enumerate(("data_processor.py", "data_stream.py", "data_pipeline.py")):
                (root / f"ex{index}").mkdir()
                (root / name).rename(root / f"ex{index}" / name)
            self.assertEqual(detect(root).key, "py05")
            self.assertEqual(main(["py05", str(root), "-f", "ex0,ex1,ex2", "--no-color", "--no-cache"]), 0)

    def test_py05_old_subject_has_three_exercises(self):
        from ftorture.projects.py05 import PROJECT
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp, "py05")
            for index, name in enumerate(("data_processor.py", "data_stream.py", "data_pipeline.py")):
                (root / f"ex{index}").mkdir()
                (root / name).rename(root / f"ex{index}" / name)
            # ex3 / ex4 present: tested
            self.assertEqual([s.key for s in PROJECT.layout(root).suites], ["ex0", "ex1", "ex2", "ex3", "ex4"])
            for name in ("ex3", "ex4", "battle.py", "capacitor.py", "tournament.py"):
                shutil.rmtree(root / name) if (root / name).is_dir() else (root / name).unlink()
            # the older subject: only ex0-ex2, and nothing missing
            self.assertEqual([s.key for s in PROJECT.layout(root).suites], ["ex0", "ex1", "ex2"])
            self.assertEqual(PROJECT.layout(root).subject, "3.1")
            self.assertIn("eval", PROJECT.layout(root).specs[0].authorized)
            self.assertNotIn("eval", PROJECT.specs[0].authorized)
            self.assertEqual(main(["py05", str(root), "--no-color", "--no-cache"]), 0)


class Py05bTests(unittest.TestCase):
    """The Codex: venv, reagents, .env, and the alchemy package tree."""

    @staticmethod
    def copy(tmp: str, changes: dict[str, tuple[str, str]] | None = None) -> Path:
        root = Path(tmp) / "codex"
        shutil.copytree(FIXTURES / "py05b", root)
        for rel, (old, new) in (changes or {}).items():
            path = root / rel
            text = path.read_text()
            assert old in text, (rel, old)
            path.write_text(text.replace(old, new))
        return root

    def test_registry_and_detection(self):
        self.assertEqual(find("py05b").key, "py05b")
        self.assertEqual(find("python-module-05b").key, "py05b")
        self.assertEqual(detect(FIXTURES / "py05b").key, "py05b")
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp)
            (root / "ft_alembic_2.py").write_text("")       # python-module-06 has ft_alembic_0..5
            self.assertNotEqual(getattr(detect(root), "key", None), "py05b")

    def test_good_submission_passes(self):
        with tempfile.TemporaryDirectory(prefix="codex good ") as tmp:
            root = self.copy(tmp)
            self.assertEqual(main(["py05b", str(root), "--lang", "en", "--no-color", "--no-cache"]), 0)
            self.assertFalse((root / "ex1/.env").exists())           # the oracle ran on a copy
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_each_mistake_is_caught(self):
        cases = {
            "venv not detected": ("ex0", {"ex0/construct.py": ("return sys.prefix != sys.base_prefix",
                                                               "return False")}),
            "crash without reagents": ("ex0", {"ex0/loading.py": ("except ImportError:", "except KeyError:")}),
            "pip and Poetry differ": ("ex0", {"ex0/pyproject.toml": ('numpy = ">=1.24"\n', "")}),
            ".env wins over the environment": ("ex1", {"ex1/oracle.py": ("load_dotenv()",
                                                                         "load_dotenv(override=True)")}),
            ".env not ignored": ("ex1", {"ex1/.gitignore": (".env", "*.log")}),
            "create_earth exposed": ("ex2", {"alchemy/__init__.py": ("import create_air",
                                                                     "import create_air, create_earth")}),
            "sys.path modified": ("ex2", {"ft_alembic_0.py": ("import elements",
                                                              "import sys\nsys.path.append('.')\nimport elements")}),
            "no relative import": ("ex3", {"alchemy/transmutation/recipes.py": ("from ..elements",
                                                                                "from alchemy.elements")}),
            "wrong potion": ("ex3", {"alchemy/potions.py": ("and '{create_air()}'", "and '{create_earth()}'")}),
            "case sensitive": ("ex4", {"alchemy/grimoire/light_validator.py": ("ingredients.lower()",
                                                                               "ingredients")}),
            "dark pair survives": ("ex4", {"alchemy/grimoire/dark_validator.py": (
                "from .dark_spellbook import dark_spell_allowed_ingredients",
                "def dark_spell_allowed_ingredients() -> list[str]:\n    return ['bats']")}),
        }
        for name, (exercise, change) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, change)
                self.assertEqual(main(["py05b", str(root), "-f", exercise, "--no-checks", "--no-color",
                                       "--no-cache"]), 1)


class FlyinTests(unittest.TestCase):
    """Fly-in: the judge replays the turns with the subject's rules."""

    QUEUE = ("nb_drones: 2\nstart_hub: s 0 0\nhub: r 1 0 [zone=restricted]\nend_hub: g 2 0\n"
             "connection: s-r [max_link_capacity=1]\nconnection: r-g\n")
    LINE = "nb_drones: 2\nstart_hub: s 0 0\nhub: a 1 0\nhub: x 0 1 [zone=blocked]\nend_hub: g 2 0\n" \
           "connection: s-a\nconnection: a-g\nconnection: s-x\nconnection: x-g\n"

    def judge(self, text: str, lines: list[str]) -> tuple[list[str], int]:
        from ftorture.projects.flyin import judge, parse_map
        return judge(parse_map(text), lines)

    def test_valid_turns(self):
        # the subject's queue example, and a column of drones in single file
        self.assertEqual(self.judge(self.QUEUE, ["D1-s-r", "D1-r D2-s-r", "D1-g D2-r", "D2-g"]), ([], 4))
        self.assertEqual(self.judge(self.QUEUE, ["D1-r-s", "D1-r D2-r-s", "D1-g D2-r", "D2-g"]), ([], 4))
        self.assertEqual(self.judge(self.LINE, ["D1-a", "D1-g D2-a", "D2-g"]), ([], 3))

    def test_each_rule_is_enforced(self):
        cases = {
            "takes 2 turns": (self.QUEUE, ["D1-r", "D1-g"]),
            "waits on the connection": (self.QUEUE, ["D1-s-r", "D2-s-r"]),
            "carries 2 drones": (self.QUEUE, ["D1-s-r D2-s-r"]),
            "holds 2 drones": (self.LINE, ["D1-a D2-a"]),
            "is blocked": (self.LINE, ["D1-x"]),
            "not connected": (self.LINE, ["D1-g"]),
            "not delivered": (self.LINE, ["D1-a", "D1-g"]),
            "moves twice": (self.LINE, ["D1-a D1-a"]),
            "after being delivered": (self.LINE, ["D1-a", "D1-g D2-a", "D1-a D2-g"]),
            "only towards a restricted zone": (self.LINE, ["D1-s-a"]),
            "does not exist": (self.LINE, ["D3-a"]),
        }
        for needle, (text, lines) in cases.items():
            with self.subTest(needle):
                problems, _ = self.judge(text, [line for line in lines if line])
                self.assertTrue(problems and needle in problems[0], problems)

    def test_simulation_lines(self):
        from ftorture.projects.flyin import simulation_lines
        out = "Planning...\n\x1b[32mD1-a\x1b[0m D2-b\nTurn 2: D1-g\n\nD1-g D2-g\n"
        self.assertEqual(simulation_lines(out), ["D1-a D2-b", "D1-g D2-g"])

    def test_detection(self):
        self.assertEqual(find("fly-in").key, "flyin")
        self.assertEqual(detect(FIXTURES / "flyin").key, "flyin")

    def copy(self, tmp: str, old: str = "", new: str = "") -> Path:
        root = Path(tmp) / "flyin"
        shutil.copytree(FIXTURES / "flyin", root)
        if old:
            path = root / "fly_in.py"
            text = path.read_text()
            self.assertIn(old, text)
            path.write_text(text.replace(old, new))
        return root

    def test_good_submission_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy(tmp)
            self.assertEqual(main(["flyin", str(root), "--lang", "en", "--no-color", "--no-cache", "-s"]), 0)

    def test_each_mistake_is_caught(self):
        cases = {
            "restricted in one turn": ("subject", 'if fly.zones[other].kind == "restricted":', "if False:"),
            "link capacity ignored": ("subject", "if self.link_use[(link, turn + 1)] >= fly.links[link]:",
                                      "if False:"),
            "traceback on a bad map": ("errors", "except (MapError, OSError) as error:", "except OSError as error:"),
        }
        for name, (suite, old, new) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = self.copy(tmp, old, new)
                self.assertEqual(main(["flyin", str(root), "-f", suite, "--no-checks", "--no-color", "--no-cache"]),
                                 1)


class AmazingTests(unittest.TestCase):
    """A-Maze-ing: the output-file judge follows the subject's rules."""

    @staticmethod
    def perfect(width: int, height: int, seed: int = 1) -> list[list[int]]:
        import random
        rng = random.Random(seed)
        grid = [[15] * width for _ in range(height)]
        seen, stack = {(0, 0)}, [(0, 0)]
        steps = ((-1, 0, 1, 4), (0, 1, 2, 8), (1, 0, 4, 1), (0, -1, 8, 2))
        while stack:
            r, c = stack[-1]
            options = [(r + dr, c + dc, a, b) for dr, dc, a, b in steps
                       if 0 <= r + dr < height and 0 <= c + dc < width and (r + dr, c + dc) not in seen]
            if not options:
                stack.pop()
                continue
            nr, nc, a, b = rng.choice(options)
            grid[r][c] &= ~a
            grid[nr][nc] &= ~b
            seen.add((nr, nc))
            stack.append((nr, nc))
        return grid

    def judge(self, grid, perfect=True, path=None, says_42=True):
        from ftorture.projects.amazing import Maze, judge
        height, width = len(grid), len(grid[0])
        maze = Maze(grid, (0, 0), (height - 1, width - 1), "")
        region = maze.region((0, 0))
        if path is None:   # the shortest path, rebuilt from the distances
            row, col, letters = height - 1, width - 1, []
            back = {(-1, 0): "S", (1, 0): "N", (0, -1): "E", (0, 1): "W"}
            while (row, col) != (0, 0):
                for (dr, dc), letter in back.items():
                    prev = (row + dr, col + dc)
                    if prev in region and region[prev] == region[(row, col)] - 1 and (row, col) in maze.passages(*prev):
                        letters.append(letter)
                        row, col = prev
                        break
            path = "".join(reversed(letters))
        maze.path = path
        return judge(maze, width, height, (0, 0), (width - 1, height - 1), perfect, says_42)[0]

    def test_valid_perfect_maze(self):
        self.assertEqual(self.judge(self.perfect(6, 5)), [])

    def test_each_rule_is_caught(self):
        grid = self.perfect(6, 5)
        loop = [row[:] for row in grid]
        r, c = next((r, c) for r in range(5) for c in range(5) if loop[r][c] & 2)
        loop[r][c] &= ~2
        loop[r][c + 1] &= ~8
        broken = [row[:] for row in grid]
        r, c = next((r, c) for r in range(5) for c in range(5) if broken[r][c] & 2)
        broken[r][c] &= ~2                     # only one side of the wall
        border = [row[:] for row in grid]
        border[0][3] &= ~1
        for name, problems in (("loop", self.judge(loop)), ("incoherent", self.judge(broken)),
                               ("border", self.judge(border)), ("path", self.judge(grid, path="E")),
                               ("42", self.judge(grid, says_42=False)),
                               ("pacman on a perfect maze", self.judge(grid, perfect=False))):
            with self.subTest(name):
                self.assertNotEqual(problems, [])

    def test_open_3x3_area(self):
        grid = [[15] * 5 for _ in range(5)]
        for r in range(5):
            for c in range(5):
                walls = 0
                walls |= 1 if r == 0 else 0
                walls |= 4 if r == 4 else 0
                walls |= 8 if c == 0 else 0
                walls |= 2 if c == 4 else 0
                grid[r][c] = walls
        self.assertTrue(any("3x3" in p for p in self.judge(grid, perfect=False)))

    def test_parse_format(self):
        from ftorture.projects.amazing import parse
        self.assertTrue(parse("9A\nC3\n\n0,0\n1,1\nES")[1])               # no final \n
        self.assertTrue(parse("9A\nC3\n0,0\n1,1\nES\n")[1])              # no empty line
        self.assertTrue(parse("9A\nCX\n\n0,0\n1,1\nES\n")[1])            # not hex
        maze, problems = parse("9A\nC3\n\n0,0\n1,1\nES\n")
        self.assertEqual(problems, [])
        self.assertEqual((maze.entry, maze.exit, maze.path), ((0, 0), (1, 1), "ES"))

    def test_registry(self):
        self.assertEqual(find("amazing").key, "amazing")
        self.assertEqual(find("a-maze-ing").key, "amazing")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a_maze_ing.py").touch()
            self.assertEqual(detect(Path(tmp)).key, "amazing")

    def test_end_to_end_with_a_small_generator(self):
        program = '''import random, sys
from collections import deque
def main():
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt"); return
    try:
        conf = dict(l.strip().split("=", 1) for l in open(sys.argv[1]) if "=" in l and not l.startswith("#"))
        w, h = int(conf["WIDTH"]), int(conf["HEIGHT"])
        ex, ey = map(int, conf["ENTRY"].split(",")); xx, xy = map(int, conf["EXIT"].split(","))
        if w < 2 or h < 2 or (ex, ey) == (xx, xy) or not (0 <= ex < w and 0 <= xx < w and 0 <= ey < h and 0 <= xy < h):
            raise ValueError("impossible parameters")
        if conf["PERFECT"] not in ("True", "False"):
            raise ValueError("PERFECT must be True or False")
    except (OSError, KeyError, ValueError) as error:
        print(f"Error: {error}"); return
    rng = random.Random(int(conf.get("SEED", "1")))
    g = [[15] * w for _ in range(h)]
    steps = ((-1, 0, 1, 4, "N"), (0, 1, 2, 8, "E"), (1, 0, 4, 1, "S"), (0, -1, 8, 2, "W"))
    seen, stack = {(0, 0)}, [(0, 0)]
    while stack:
        r, c = stack[-1]
        opts = [(r + a, c + b, x, y) for a, b, x, y, _ in steps if 0 <= r + a < h and 0 <= c + b < w and (r + a, c + b) not in seen]
        if not opts:
            stack.pop(); continue
        nr, nc, x, y = rng.choice(opts); g[r][c] &= ~x; g[nr][nc] &= ~y; seen.add((nr, nc)); stack.append((nr, nc))
    prev = {(ey, ex): None}; q = deque([(ey, ex)])
    while q:
        r, c = q.popleft()
        for a, b, x, _, letter in steps:
            if not g[r][c] & x and (r + a, c + b) not in prev:
                prev[(r + a, c + b)] = (r, c, letter); q.append((r + a, c + b))
    path, cell = "", (xy, xx)
    while prev[cell]:
        r, c, letter = prev[cell]; path = letter + path; cell = (r, c)
    print("the maze is too small for the 42 pattern")
    with open(conf["OUTPUT_FILE"], "w") as f:
        f.write("\\n".join("".join("%X" % v for v in row) for row in g) + f"\\n\\n{ex},{ey}\\n{xx},{xy}\\n{path}\\n")
main()
'''
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a_maze_ing.py").write_text(program)
            self.assertEqual(main(["amazing", tmp, "--no-checks", "-f", "errors,perfect", "--no-color",
                                   "--no-cache"]), 0)
            self.assertEqual(main(["amazing", tmp, "--no-checks", "-f", "pacman", "--no-color", "--no-cache"]), 1)
