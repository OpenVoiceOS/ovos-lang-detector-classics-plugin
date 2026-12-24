"""Compare the tables and examples of the pages with the source files.

Standard library only. It reads the sources as text and never imports them.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "ovos_lang_detector_classics_plugin"
PREFIX = "ovos-lang-detector-plugin-"

errors = []


def check(what, documented, actual):
    print(f"compared: {what}")
    if documented != actual:
        errors.append(f"{what}\n  pages:  {documented}\n  source: {actual}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(page):
    """Cells of each table row of a page."""
    return [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in read(page).splitlines() if line.startswith("|")]


def cell(text):
    return text.strip("`")


# entry points
project = tomllib.loads(read("pyproject.toml"))["project"]
entry_points = {name: tuple(target.split(":"))
                for name, target in project["entry-points"]["opm.lang.detect"].items()}

readme_plugins = {cell(r[0]): cell(r[1]) for r in rows("README.md")
                  if len(r) == 3 and r[0].startswith(f"`{PREFIX}")}
check("README plugin table", readme_plugins,
      {name: cls for name, (_, cls) in entry_points.items()})

detectors = {cell(r[0]): (cell(r[2]), cell(r[1])) for r in rows("docs/algorithms.md")
             if len(r) == 3 and r[0].startswith(f"`{PREFIX}")}
check("docs/algorithms.md detector table", detectors,
      {name: target for name, target in entry_points.items() if name != f"{PREFIX}voter"})

# config keys that each class reads
keys = set()
default_weights = None
default_lang = None
with_default = set()
for name, (module, cls) in entry_points.items():
    path = module.replace(".", "/")
    path = f"{path}/__init__.py" if module == PACKAGE else f"{path}.py"
    tree = ast.parse(read(path))
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    for call in ast.walk(node):
        if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.config.get":
            key = call.args[0].value
            keys.add((name, key))
            if key == "weights":
                default_weights = ast.literal_eval(call.args[1])
                with_default.add((name, key))
    for value in ast.walk(node):
        if isinstance(value, ast.BoolOp) and ast.unparse(value.values[0]).startswith("self.config.get("):
            with_default.add((name, value.values[0].args[0].value))
        if isinstance(value, ast.BoolOp) and ast.unparse(value.values[0]) == "self.config.get('lang')":
            default_lang = value.values[1].value

key_rows = {(cell(r[0]), cell(r[1])): r[2] for r in rows("README.md")
            if len(r) == 4 and r[0].startswith(f"`{PREFIX}")}
check("README config keys", sorted(key_rows), sorted(keys))
check("README keys with no default", sorted(k for k, d in key_rows.items() if d == "not set"),
      sorted(keys - with_default))
check("README default of cld2 lang", cell(key_rows.get((f"{PREFIX}cld2", "lang"), "")), default_lang)

block = json.loads(re.search(r"```json\n(.*?)```", read("README.md"), re.S).group(1))
check("README detection_module", block["language"]["detection_module"] in entry_points, True)
check("README default weights", block["language"][f"{PREFIX}voter"]["weights"], default_weights)

weight_rows = {cell(r[0]): float(r[1]) for r in rows("docs/voting.md")
               if len(r) == 2 and r[0].startswith(f"`{PREFIX}")}
check("docs/voting.md default weights", weight_rows, default_weights)

# example output comments against the test assertions
tests = read("tests/test_cld2.py")
readme = read("README.md")
for code, comment in (
        ('self.assertEqual(Pycld2Detector().detect(PORTUGUESE), "pt")', "# pt"),
        ('self.assertEqual(Pycld2Detector().detect_probs(PORTUGUESE), {"pt": 0.97})', "# {'pt': 0.97}"),
        ('self.assertEqual(Pycld2Detector().detect("ok"), "en-US")', "# en-US")):
    check(f"README example comment {comment}", (comment in readme, code in tests), (True, True))
check("docs/python.md voter value",
      ("# 0.776" in read("docs/python.md"), '["pt"], 0.776)' in tests), (True, True))
sentence = re.search(r'^PORTUGUESE = "(.*)"$', tests, re.M).group(1)
for page in ("README.md", "docs/python.md"):
    quoted = set(re.findall(r'detect(?:_probs)?\("([^"]*)"\)', read(page)))
    check(f"{page} example sentences", quoted - {sentence, "ok"}, set())

# imports of this package in the Python examples
for page in ("README.md", "docs/python.md"):
    for module, name in re.findall(rf"^from ({PACKAGE}[\w.]*) import (\w+)$", read(page), re.M):
        check(f"{page} import {name}", (module, name) in entry_points.values(), True)

for error in errors:
    print(f"DIFFERENCE: {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
