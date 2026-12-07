#!/usr/bin/env python3
"""Restore XLIFF numbered markers to verified game-source tokens in a PO file.

Usage: python utils/repair_catalog.py languages/Ja/LC_MESSAGES/endless-sky.po [--write]
Without --write, only report the proposed repairs. Unverified or ambiguous entries
are reported and left unchanged. Run prepare_language.py afterward to compile MO.
"""
import argparse
import ast
import collections
import pathlib
import re

from extract_pot import tokenize
from prepare_language import encode

INLINE = re.compile(r"\t|\n|<[^>\n]+>")
MARKER = re.compile(r"\{([0-9]+)\}")


def numbered(text):
    tokens = []

    def replace(match):
        tokens.append(match.group())
        return "{" + str(len(tokens)) + "}"

    return INLINE.sub(replace, text), tokens


def field(block, name):
    match = re.search(r'^' + name + r' ("(?:\\.|[^"\\])*")(?:\n"(?:\\.|[^"\\])*")*', block, re.M)
    if not match:
        return ""
    return "".join(ast.literal_eval(part.group()) for part in re.finditer(r'"(?:\\.|[^"\\])*"', match.group()))


def replace_field(block, name, value):
    pattern = r'^' + name + r' ("(?:\\.|[^"\\])*")(?:\n"(?:\\.|[^"\\])*")*'
    return re.sub(pattern, lambda _: name + ' "' + encode(value) + '"', block, flags=re.M)


def source_index(root):
    index = collections.defaultdict(dict)
    for path in sorted((root / "data").rglob("*.txt")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for token in tokenize(line):
                key, tokens = numbered(token)
                if tokens:
                    index[key].setdefault(token, set()).add((path.relative_to(root).as_posix(), number))
    for path in sorted((root / "source").rglob("*.cpp")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for literal in re.finditer(r'"(?:\\.|[^"\\])*"', line):
                try:
                    token = ast.literal_eval(literal.group())
                except (ValueError, SyntaxError):
                    continue
                key, tokens = numbered(token)
                if tokens:
                    index[key].setdefault(token, set()).add((path.relative_to(root).as_posix(), number))
    return index


def repair(text, index):
    blocks = re.split(r"\n\s*\n", text.strip())
    repaired, unresolved = [], []
    for i, block in enumerate(blocks):
        original = field(block, "msgid")
        if not MARKER.search(original):
            continue
        candidates = index.get(original, {})
        references = set((m[0], int(m[1])) for m in re.findall(r"^#: (.+):(\d+)$", block, re.M))
        referenced = [source for source, refs in candidates.items() if refs & references]
        choices = referenced or list(candidates)
        if len(choices) != 1:
            unresolved.append((field(block, "msgctxt"), original, len(choices)))
            continue
        source = choices[0]
        _, tokens = numbered(source)
        translation = field(block, "msgstr")
        # Missing inline markers must be reviewed rather than silently dropping a name/key.
        expected = collections.Counter(MARKER.findall(original))
        if collections.Counter(MARKER.findall(translation)) != expected:
            unresolved.append((field(block, "msgctxt"), original, "translation markers differ"))
            continue
        restored = MARKER.sub(lambda m: tokens[int(m[1]) - 1], translation)
        blocks[i] = replace_field(replace_field(block, "msgid", source), "msgstr", restored)
        repaired.append(field(block, "msgctxt") or original[:60])
    return "\n\n".join(blocks) + "\n", repaired, unresolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=pathlib.Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    root = pathlib.Path(__file__).resolve().parent.parent
    result, repaired, unresolved = repair(args.catalog.read_text(encoding="utf-8"), source_index(root))
    print(f"Verified repairs: {len(repaired)}; unresolved entries: {len(unresolved)}")
    for context, text, reason in unresolved:
        print(f"  {context}: {reason}: {text[:140]!r}")
    if args.write:
        args.catalog.write_text(result, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
