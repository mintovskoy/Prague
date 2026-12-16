"""Check Prague's source resources with the exact Fluent parser bundled in Gecko."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
project = here.parent
upstream = project / "src"
ru = project / "locale-upstream" / "ru"
overlay = here / "overlay"
sys.path.insert(0, str(upstream / "third_party" / "python" / "fluent.syntax"))
sys.path.insert(0, str(upstream / "third_party" / "python" / "typing_extensions"))
from fluent.syntax.parser import FluentParser
from fluent.syntax import ast

parser = FluentParser(with_spans=False)
def resources(file):
    value = parser.parse(file.read_text(encoding="utf-8"))
    result = {}
    for node in value.body:
        if isinstance(node, ast.Junk):
            raise ValueError(f"Invalid Fluent syntax in {file}: {node.annotations!r}")
        if not isinstance(node, (ast.Message, ast.Term)):
            continue
        key = type(node).__name__, node.id.name
        if key in result:
            raise ValueError(f"Duplicate in {file}: {key!r}")
        result[key] = {item.id.name for item in node.attributes}
    return result

count = 0
for path in sorted(overlay.rglob("*.ftl")):
    rel = path.relative_to(overlay).as_posix()
    if rel.startswith("l10n/ru/"):
        source = ru / rel[len("l10n/ru/"):].replace("branding/prague/", "branding/official/")
    else:
        source = upstream / rel.replace("branding/prague/", "branding/unofficial/")
    before = resources(source)
    after = resources(path)
    if before != after:
        raise ValueError(f"FTL keys or attributes changed: {rel}")
    print(f"OK  {len(after):4}  {rel}")
    count += len(after)
print(f"Fluent validation passed: {count} messages and terms")
