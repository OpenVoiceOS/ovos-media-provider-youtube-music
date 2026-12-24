"""Compare the tables of README.md and docs/ with the source files, read as text."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "ovos_media_provider_youtube_music"
CLASS = "YouTubeMusicMediaProvider"
# the languages that have a language leader, in the order of the words table
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE",
           "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]

failures = []


def compare(what, documented, source):
    if documented == source:
        print(f"ok   {what}")
    else:
        failures.append(what)
        print(f"FAIL {what}\n  docs:   {documented}\n  source: {source}")


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def table(name, *header):
    """The rows of the table with this header, as lists of cells without backticks."""
    rows, inside = [], False
    for line in page(name).splitlines():
        cells = [c.strip().replace("`", "").replace("\\|", "|")
                 for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if tuple(cells) == header:
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not set(line) <= set("|-: "):
            rows.append(cells)
    if not rows:
        failures.append(f"{name}: no table {header}")
        print(f"FAIL {name}: no table {header}")
    return rows


def assigned(body, target):
    for node in body:
        if isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign):
            names = [node.target.id] if isinstance(node.target, ast.Name) else []
        else:
            continue
        if target in names:
            return node.value
    raise LookupError(target)


tree = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == CLASS)
functions = {n.name: n for n in [*tree.body, *cls.body] if isinstance(n, ast.FunctionDef)}
project = tomllib.loads(page("pyproject.toml"))["project"]

# configuration keys and defaults
config = {}
for node in ast.walk(cls):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        config[node.args[0].value] = node.args[1].value
compare("README.md config table",
        {r[0]: r[1] for r in table("README.md", "Key", "Default", "Effect")},
        {k: str(v) for k, v in config.items()})

# the mycroft.conf block
name = assigned(cls.body, "name").value
block = json.loads(re.search(r"```json\n(.*?)```", page("README.md"), re.S).group(1))
compare("README.md mycroft.conf block", block,
        {"intents": {"ovos-ocp-pipeline-plugin": {"media_providers": {name: config}}}})

# the Python example
example = ast.parse(re.search(r"```python\n(.*?)```", page("README.md"), re.S).group(1))
imported = [a.name for n in example.body
            if isinstance(n, ast.ImportFrom) and n.module == PACKAGE.name for a in n.names]
compare("README.md example import", imported, [CLASS])

# entry point
entry = project["entry-points"]["opm.media.provider"]
compare("docs/pipeline.md entry point",
        table("docs/pipeline.md", "Entry point group", "Name", "Class"),
        [["opm.media.provider", k, v] for k, v in entry.items()])
compare("provider name and entry point name", [name], list(entry))

# served media types
served = [e.attr for e in assigned(cls.body, "SERVED_MEDIA").elts]
compare("docs/pipeline.md media types",
        sorted(r[0] for r in table("docs/pipeline.md", "Media type")), sorted(served))

# the tutubo floor
floor = next(d.split(">=")[1] for d in project["dependencies"] if d.startswith("tutubo>="))
compare("docs/pipeline.md tutubo floor",
        re.findall(r"`tutubo` (\S+) or higher", page("docs/pipeline.md")), [floor])

# the searches of one request
searches = [[kind.elts[0].attr, "max_results" if isinstance(kind.elts[1], ast.Attribute)
             else str(kind.elts[1].value)]
            for kind in assigned(functions["search"].body, "kinds").elts]
compare("docs/search.md searches",
        [r[:2] for r in table("docs/search.md", "Search", "Items read",
                              "What the provider returns")], searches)

# score constants
weight = assigned(functions["_confidence"].body, "score").left.value
compare("docs/search.md constants",
        {r[0]: r[1] for r in table("docs/search.md", "Constant", "Value", "Effect")},
        {"title weight": str(weight),
         "NAMED_COLLECTION": str(assigned(tree.body, "NAMED_COLLECTION").value)})

# words of the service name
loop = next(n for n in functions["_without_service"].body if isinstance(n, ast.For))
vocs = [e.value for e in loop.iter.elts]
locales = sorted(p.name for p in (PACKAGE / "locale").iterdir() if p.is_dir())
order = LEADERS + [lang for lang in locales if lang not in LEADERS]
words = []
for lang in order:
    row = [lang]
    for voc in vocs:
        path = PACKAGE / "locale" / lang / f"{voc}.voc"
        lines = path.read_text(encoding="utf-8").split("\n") if path.is_file() else []
        row.append(", ".join(line.strip() for line in lines if line.strip()) or "en-US words")
    words.append(row)
compare("docs/search.md service name words",
        table("docs/search.md", "Language", *(f"{voc}.voc" for voc in vocs)), words)

# arguments of search()
args = functions["search"].args
positional = args.args[1:]
pairs = list(zip(positional, [None] * (len(positional) - len(args.defaults)) + args.defaults))
pairs += list(zip(args.kwonlyargs, args.kw_defaults))
used = {n.id for n in ast.walk(functions["search"]) if isinstance(n, ast.Name)}
signature = [[a.arg,
              "required" if d is None else ast.unparse(d).replace("'", '"'),
              "yes" if a.arg in used else "no"] for a, d in pairs]
compare("docs/python.md search() arguments",
        table("docs/python.md", "Argument", "Default", "The provider reads it"), signature)

print(f"{len(failures)} difference(s)")
sys.exit(1 if failures else 0)
