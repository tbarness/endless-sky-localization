# Japanese early game translation repairs

Completed December 3, 2026, following the repair order in
[the screenshot audit](japanese-screenshot-audit.md).

## Catalog repair

All 267 Japanese entries containing numbered XLIFF markers were matched against
verified game-source text. Their source keys and translations now use literal
tabs/newlines and the original named tokens, including `<planet>`, `<last>`, and
`<View star map>`. The existing Japanese wording was preserved. The runtime no
longer assumes that `{1}` means an indentation tab.

The catalog now has 1,085 entries including its header: the previous 993 plus 92
new singular/plural entries. Additions cover the screenshot gaps: port and help
headings, player statistics, missing job titles, displayed destination names,
Local Map and its description, early ship components, quantities, prices,
ship-name prompts, and the pilot-name confirmation. The menu name is now
`日本語`. The Japanese MO was regenerated from the repaired PO.

These additions address the audited early-game scenarios. The expanded template
also contains untranslated material elsewhere in the game; this is not a complete
Japanese translation of every game message.

## Runtime changes

- `Translations::Format()` translates a complete template before inserting literal
  values. It preserves player-entered names rather than translating those values.
- Help paragraphs are translated before command names become keybindings.
- Authored mission fragments and displayed destination names are translated
  before insertion into conversation and mission templates. Logs, notices, and
  spaceport news also translate their templates before substitutions.
- Prices and cargo/bunk quantities use named templates and plural lookup.
- Ship-name prompts, selected-system text, pilot-name confirmation, installed
  counts, category headings, and player piracy-rating rows are localized before
  their dynamic values are assembled.

Game identifiers, destination objects, and asset names remain unchanged; the new
catalog entries supply their displayed translations.

## Maintenance tools

- `utils/repair_catalog.py` previews or restores numbered inline markers only
  when their mapping can be verified. It refuses ambiguous mappings and missing
  translation markers and is safe to rerun on the repaired catalog.
- `utils/prepare_language.py` now checks named placeholders before replacing MO.
  Its diagnostic output also tolerates Windows console encodings.
- `utils/extract_game_pot.py` expands extraction beyond interface labels and
  preserves the existing translation inventory and context IDs. The regenerated
  POT contains 11,524 entries covering data display text and direct C++ display
  and translation calls. Dynamic constructions still require explicit templates.

Commands and editing guidance are in [languages/README.md](../languages/README.md).

## Validation

- The Windows x64 Release game and unit-test executable built successfully.
- All **100 C++ test cases passed, with 78,630 assertions**. Coverage includes the
  nine previously failing tutorial passages, unchanged named tokens, literal
  player names, alternate keybindings, Japanese quantities, ship prompts, missing
  labels, and English fallback.
- All **six Python catalog-tool tests passed**, including full Japanese PO/MO
  translation agreement, marker restoration, ambiguity handling, placeholder
  validation, and extraction of plurals and fallback mission titles.
- The rebuilt executable's version check returned exit code 0.
- Headless game loading with an isolated Japanese profile completed parsing but
  returned exit code 1 because of content warnings. The previous executable
  produced identical diagnostics after timestamps were removed: unrecognized
  `confusion` data objects and undefined references to events, governments,
  outfits, planets, and ships. These are existing data/source issues, not new
  localization diagnostics. Logs are under `build/localization-check` as
  `repaired-load-*` and `baseline-load-*`.

The graphical screenshot scenarios have not yet been replayed. Automated checks
verify text lookup and substitution; they do not verify final visual layout.

## Playtesting the repaired build

The executable is `build/clang-cl/Release-localized/Endless Sky.exe`. Required
DLLs are alongside it; resources remain in the repository. The previous Release
build was removed at the user's request after its playtest ended.

Double-click `build/clang-cl/Release-localized/Play Japanese Test.cmd` to use a
separate profile at `build/localization-playtest-ja`, with Japanese preselected.
Create a new pilot there and repeat the screenshot scenarios. This profile keeps
normal saves and preferences separate and allows tutorial help to appear again.

Previously generated mission text in an existing save may retain its stored
English wording. The name fields still have the separately identified IME input
limitations; this repair addresses the translation audit.

## Star system catalog expansion

Added a dedicated Japanese entry for every one of the 694 top-level system
definitions in the current source data. Each uses the exact English source
identifier in both `msgid` and `msgctxt "System-NAME"`, with source file/line
references. All nine previously translated system names retain their Japanese
text and their legacy entries. Of the 694 dedicated entries, 634 have Japanese
display text and 60 retain alphanumeric designations such as `E-4183` and
`Ae Il A-3`.

Real and fictional proper names use Japanese transliterations; descriptive
names and musical terms use Japanese wording. These newly authored translations
can be reviewed directly in the PO. No English source identifiers, links, or
save-file identifiers were changed.

Updated `utils/extract_game_pot.py` to assign `System-NAME` contexts to source
system definitions even without an existing PO entry. Regenerated
`languages/endless-sky.pot` and compiled
`languages/Ja/LC_MESSAGES/endless-sky.mo`. The Japanese PO/MO now contain 1,779
entries including the header. The existing runtime supports these contextual
entries through both explicit context lookup and text-only display lookup, so
the game executable does not need a code change for this expansion.

Validation for this expansion:

- All **101 C++ test cases passed, with 80,710 assertions**. A new test reads
  system definitions using the game's own data parser, then checks every system
  against the compiled Japanese catalog through explicit context lookup and
  the text-only lookup used by current map labels and mission substitutions.
- All **seven Python tests passed**, including a new extraction regression for
  quoted names, apostrophes, numerical names, and nested system references.
- A separate catalog audit confirmed exactly 694 unique system entries in both
  PO and POT, matching source references, with all 1,085 previous PO entries
  unchanged. PO/MO agreement and placeholder checks passed.
- `git diff --check` passed. Visual layout still needs playtesting.

Restart the same `Play Japanese Test.cmd` launcher, or switch away from Japanese
and back, to load the updated catalog. Existing map knowledge and pilot saves
can be used to check system labels. Names already substituted into stored
mission text may retain their old wording until a new mission is generated.

## Normal build package

After successful user playtesting, the build was packaged with resources and
runtime DLLs at `install/Endless Sky`. Run its `Endless Sky.exe` directly and
select Japanese in Preferences. The remaining untranslated descriptions were
left in English as requested. See
[windows-ready-to-run-build.md](windows-ready-to-run-build.md) for package
contents, profile behavior, reproduction steps, and verification details.
