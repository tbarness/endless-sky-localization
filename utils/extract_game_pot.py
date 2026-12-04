#!/usr/bin/env python3
"""Extract game display text, retaining the existing catalogs' context IDs.

Usage: python utils/extract_game_pot.py languages/endless-sky.pot
Includes the existing translated inventory, data descriptions and display names,
conversation/help paragraphs, interface labels, and explicit C++ translation and
display calls. Internal conditions and identifiers are not generally extracted.
"""
import ast
import pathlib
import re
import sys

from extract_pot import tokenize
from prepare_language import encode
from repair_catalog import field

LITERAL = r'"(?:\\.|[^"\\])*"'
STRINGS = '(?:' + LITERAL + r'\s*)+'
CALL = re.compile(r'(?:Translations::(?:Get|Format|GetPlural)|(?:\w+\.|\w+->)(?:Draw|DrawTruncatedPair)|\w*Labels\.push_back)\s*\(\s*(' + STRINGS + ')')


def extract(root):
    entries, by_text = {}, {}

    def add(text, reference, context="", plural=""):
        if not text:
            return
        keys = by_text.get(text, []) if not context else []
        key = (context, text)
        if not keys:
            keys = [key]
            by_text.setdefault(text, []).append(key)
        for key in keys:
            record = entries.setdefault(key, {"refs": set(), "plural": plural})
            if reference:
                record["refs"].add(reference)
            if plural:
                record["plural"] = plural

    # Retain the translation inventory and its contextual distinctions during
    # migration from the original XLIFF export.
    for catalog in sorted((root / "languages").glob("*/LC_MESSAGES/endless-sky.po")):
        for block in re.split(r"\n\s*\n", catalog.read_text(encoding="utf-8").strip()):
            text = field(block, "msgid")
            refs = re.findall(r"^#: (.+)$", block, re.M)
            add(text, " ".join(refs), field(block, "msgctxt"), field(block, "msgid_plural"))

    for path in sorted((root / "data").rglob("*.txt")):
        kind = ""
        mission_name, explicit_name, mission_reference = "", False, ""
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            tokens = tokenize(line)
            if not tokens:
                continue
            reference = f"{path.relative_to(root).as_posix()}:{number}"
            if not line.startswith((' ', '\t')):
                if kind == "mission" and not explicit_name:
                    add(mission_name, mission_reference)
                kind = tokens[0]
                mission_name, explicit_name, mission_reference = "", False, reference
                if kind == "mission" and len(tokens) > 1:
                    mission_name = tokens[1]
                if kind == "system" and len(tokens) > 1:
                    add(tokens[1], reference, context="System-" + tokens[1])
                elif kind in {"outfit", "ship", "planet"} and len(tokens) > 1:
                    add(tokens[1], reference)
            if kind in {"outfit", "ship", "planet", "system", "mission", "start"}:
                if tokens[0] in {"name", "description", "display name", "plural"} and len(tokens) > 1:
                    add(tokens[1], reference)
                    if kind == "mission" and tokens[0] == "name":
                        explicit_name = True
            if kind in {"conversation", "help"} and line.lstrip().startswith('`'):
                add(tokens[0], reference)
            for keyword in ("wrapped label", "wrapped button", "label", "button"):
                words = keyword.split()
                if tokens[:len(words)] == words:
                    index = len(words) + (words[-1] == "button")
                    if len(tokens) > index:
                        add(tokens[index], reference)
                    break
        if kind == "mission" and not explicit_name:
            add(mission_name, mission_reference)

    for path in sorted((root / "source").rglob("*.cpp")):
        content = path.read_text(encoding="utf-8")
        for match in CALL.finditer(content):
            text = "".join(ast.literal_eval(m.group()) for m in re.finditer(LITERAL, match[1]))
            reference = f"{path.relative_to(root).as_posix()}:{content.count(chr(10), 0, match.start()) + 1}"
            plural = ""
            if "GetPlural" in match[0]:
                second = re.match(r'\s*,\s*(' + STRINGS + ')', content[match.end():])
                if second:
                    plural = "".join(ast.literal_eval(m.group()) for m in re.finditer(LITERAL, second[1]))
            add(text, reference, plural=plural)
    return entries


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = pathlib.Path(__file__).resolve().parent.parent
    entries = extract(root)
    output = ['# Endless Sky game translation template.', 'msgid ""', 'msgstr ""',
              '"Project-Id-Version: Endless Sky\\n"', '"MIME-Version: 1.0\\n"',
              '"Content-Type: text/plain; charset=UTF-8\\n"', '"Content-Transfer-Encoding: 8bit\\n"', '']
    for (context, text), record in sorted(entries.items()):
        refs = sorted(record['refs'])
        if refs:
            output.append('#: ' + ' '.join(refs[:4]))
        if context:
            output.append('msgctxt "' + encode(context) + '"')
        output.append('msgid "' + encode(text) + '"')
        if record['plural']:
            output.extend(['msgid_plural "' + encode(record['plural']) + '"', 'msgstr[0] ""', 'msgstr[1] ""'])
        else:
            output.append('msgstr ""')
        output.append('')
    pathlib.Path(sys.argv[1]).write_text('\n'.join(output), encoding='utf-8', newline='\n')
    print(f'Extracted {len(entries)} display entries')


if __name__ == '__main__':
    main()
