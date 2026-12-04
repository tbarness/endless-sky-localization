# Translations

Choose the language using the language button on the main menu. The choice is
saved in `language.txt` in the game's configuration directory and restored on
startup. English uses the original strings. Missing translations fall back to
English.

The runtime uses the built-in `MoCatalog` gettext-compatible reader, so no
separate gettext runtime DLL or operating system locale installation is needed.
Catalogs are loaded from the game's resource directory:

```
languages/<code>/LC_MESSAGES/endless-sky.mo
fonts/<code>/*.ttf
```

Keep the directory code identical for catalogs and fonts (currently `Ja` and
`Zh`). An optional `X-Language-Name` catalog header supplies the menu name;
otherwise the folder name is shown.

`.pot` is the translation template and `.po` is the editable translation source.
After editing a `.po`, compile it with GNU gettext's `msgfmt`, for example:

```
msgfmt languages/Ja/LC_MESSAGES/endless-sky.po -o languages/Ja/LC_MESSAGES/endless-sky.mo
```

The game reads `.mo` files, not `.po` or `.pot`. Reselect the language or restart
the game after updating a catalog. Catalogs and fonts are included in CMake
installations and macOS bundles.

Display text is translated before measuring, truncating, or wrapping. Joined
descriptions are also looked up paragraph by paragraph, preserving indentation
and newlines. Catalog keys use the exact source text, including literal tabs and
named tokens such as `<planet>` or `<View star map>`. Keep these tokens in the
translation, rearranging them as needed for Japanese grammar.
Context IDs are supported; where display code supplies only English text, lookup
uses the first matching contextual entry if no context-free entry exists.

Conversation and mission templates are translated before player substitutions
and phrase expansion. Previously generated mission text and log entries saved
in a pilot file retain their stored wording. Text absent from a catalog remains
in English, including interface labels without translated entries.

## Catalog maintenance

The Japanese catalog's original XLIFF export used `{1}`, `{2}`, etc. in place of
inline tags. These have been restored to verified source tokens. If importing
another copy of that export, review the proposed repairs first:

```
python utils/repair_catalog.py languages/Ja/LC_MESSAGES/endless-sky.po
python utils/repair_catalog.py languages/Ja/LC_MESSAGES/endless-sky.po --write
```

The repair tool refuses ambiguous mappings and translations with missing markers.
It changes a marker only when its meaning can be verified against the game source.
It is not necessary for ordinary edits to the repaired PO.

Rebuild the template and compile the edited catalog with the included Python 3
tools; no separate gettext installation is required for this workflow:

```
python utils/extract_game_pot.py languages/endless-sky.pot
python utils/prepare_language.py languages/Ja/LC_MESSAGES/endless-sky.po languages/Ja --name 日本語
python -m unittest discover -s tests/localization -v
```

The game extractor retains the existing catalog inventory and context IDs, and
adds data descriptions, display names, help and conversation paragraphs, static
interface text, and literals passed directly to C++ translation/display calls.
Dynamic constructions may still need explicit templates and extraction support.
The compiler checks that named placeholders are preserved before replacing MO.
GNU `msgfmt` remains an alternative compiler.

Star systems use `msgctxt "System-NAME"`, where `NAME` is the exact English
system identifier from the source data. Keep that English identifier in `msgid`
as well, and put the Japanese display name in `msgstr`, for example:

```po
msgctxt "System-Sirius"
msgid "Sirius"
msgstr "シリウス"
```

The Japanese catalog covers all 694 current source systems. Alphanumeric
designations such as `E-4183` retain their original spelling. The extractor
creates these contexts automatically in the template; when adding a system,
copy its template entry into the Japanese PO, translate it, and recompile MO.
Existing legacy contexts remain available for compatibility. Both contextual
lookup and the current text-only map/mission lookup can retrieve the entries.

Use a fresh pilot when checking repaired mission templates. A saved mission may
already contain its final English text; changing the catalog cannot reconstruct
the original template from that stored text. The repair does not add Japanese
IME support to the pilot-name field.
