"""Unit and integration tests for the Python test framework (py00, py01)."""
from pathlib import Path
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
        for key, name in (("py04", "python-module-04"), ("py05", "python-module-05")):
            self.assertEqual(find(key).key, key)
            self.assertEqual(find(name).key, key)
            self.assertEqual(detect(FIXTURES / key).key, key)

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
