# Japanese screenshot translation audit

The recommended repairs have since been implemented. See
[the repair results and playtest instructions](japanese-repair-results.md).

Investigated December 3, 2026. All ten images in `Endless Sky Issues Screenshots`
were inspected and compared with the game source, Japanese PO file, compiled MO
catalog, and current lookup code. No game source, catalogs, or executable were
changed during this investigation.

The screenshots show both missing catalog coverage and failures to retrieve
translations that already exist. The James dialogue and keyboard-help passages
are translated in both PO and MO. Their English display is caused by mismatched
lookup keys and, for help, substitution before lookup. Other labels and outfit
descriptions are absent from the Japanese catalog.

## Findings for each screenshot

| Screenshot | Finding |
| --- | --- |
| `James Story Third Line.png` | The retirement-home passage is translated as `ES10-0139`. The game source uses a literal tab and `<planet>`, while the catalog key uses `{1}` and `{2}`. The lookup cannot match the source template. |
| `James Story FourthLine.png` | The player introduction and the following James passages have translations: `ES10-0146`, `ES10-0147`, `ES10-0149`, and `ES10-0150`. Their names, destination, and inserted trade/outfitter phrases are numbered placeholders in the catalog. The preceding static line, `ES10-0145`, translates because its only placeholder is the indentation tab. The inserted phrases themselves also have translations (`ES10-0029` and `ES10-0030`), but mission substitution expansion does not translate these display fragments. |
| `Help Tip Navigation.png` | Both highlighted paragraphs are translated (`ES10-0579` and `ES10-0581`). Their catalog keys use numbered markers for keybindings, while the source uses `<View star map>`, `<Initiate hyperspace jump>`, and `<Land on planet / station>`. `GameData::HelpMessage()` replaces these with actual keys before display-text lookup. The generated `Navigation:` heading has no exact entry. |
| `Trading Key Output.png` | The first paragraph is translated (`ES10-0608`) but has the same keybinding mismatch and early-substitution problem. The other paragraphs have no command placeholders, which explains why they translate. The catalog has `Trading`, but the generated heading is `Trading:`. |
| `Player Information.png` | The final help paragraph is translated (`ES10-0576`) but its `<View player info>` command marker becomes a numbered placeholder in PO and an actual key in the displayed text. The catalog has `Player Info`, not the generated `Player Info:` heading. Exact entries for labels such as `player:`, `net worth:`, `time played:`, `combat rating:`, `rank:`, `experience:`, `piracy threat:`, and `licenses:` are missing. `cargo:` exists, but the game draws an assembled string such as `cargo: minimal`, which does not match it. |
| `Buying a New Ship After Taking Out the Loan.png` | Translations exist for the introductory fragment (`ES10-0737`) and the singular/plural closing fragments (`ES10-0738` and `ES10-0739`). `ShipyardPanel::Buy()` joins these with the ship model before lookup. The complete Sparrow prompt has no matching entry. |
| `Play Menu Spaceport Untranslated.png` | The actual button text is the dynamic port name `Space_port`, defined in `Port.cpp`. The underscore marks the shortcut and is hidden when rendered. The Japanese catalog has no entry for this key. References to Spaceport inside translated sentences do not provide a translation for the button. |
| `Outfitter Local Map Untranslated.png` | Exact Japanese entries for `Local Map`, its data-chip description, `Special`, and `Licenses` are absent. The sentence `This map reveals minables.` and the sampled component names `X2200 Ion Steering` and `LP036a Battery Pack` also have no Japanese entries. These require additional catalog coverage. |
| `Mission Screen Untranslated Planets, UI Elements.png` | James's mission title and description are translated (`ES10-0027` and `ES10-0028`) but use numbered markers where source uses `<planet>` and `<destination>`. `Delivery to {1}` and `Rush delivery to {1}` likewise exist. Other shown job templates, including `Bring tourists`, `Bulk delivery`, `Passenger transport`, and the sampled worker/miner transports, have no matching title entries. `Missions available here:`, `Your current missions:`, and `Abort` are absent. Planet/system names such as New Greenland and Arcturus do have entries, but names inserted into larger English strings are not looked up separately. |
| `Untranslated Strings Modules and Credits.png` | The suffix ` credits` is translated (`ES10-0857`), but the game passes `480,000 credits` to lookup after formatting the number. Likewise, ` tons` is translated (`ES10-0859`), but complete quantities do not match that fragment. `Engines` exists (`ES10-0388`), while the component-list heading is `Engines:`. Exact entries for `Power:` and `Systems:` and the sampled equipment names are absent. |

The `OK` button is not evidence of a failed lookup: the catalog explicitly
translates `OK` as `OK`. It also translates `[ok]` as `[OK]`.

## Why the existing translations are missed

The PO header identifies it as a conversion from
`Endless_Sky_F10M_en-en_us-ja-MT.mxliff`. The resulting gettext keys retain
numbered inline markers instead of the exact source tokens. For example:

```
Source:  [tab]"I'm looking forward to traveling with you, Captain <last>," says James.
PO key:  {1}"I'm looking forward to traveling with you, Captain {2}," says James.
```

The earlier integration only converted tabs to `{1}` for lookup. It did not
convert the remaining placeholders or restore them to the game's substitution
tokens in the translation. Additionally, it treats `{1}` in a retrieved
translation as a tab, even though `{1}` can represent a keybinding or destination
in other messages. That assumption needs to be removed or restricted to a
verified mapping.

Help has an additional ordering issue: command names are expanded to the player's
actual bindings before lookup. The same issue affects messages assembled from
translated fragments and dynamic values. Whole-string lookup cannot recognize
the constituent translations after assembly.

These were gaps in the earlier integration. Its initial bundled-catalog tests
covered static starting-scenario text and did not exercise these token-bearing
tutorial messages.

## Evidence and validation

The Japanese PO and MO each contain 993 entries, including the header. Every PO
translation is represented in MO when matching by English text and allowing
context differences. Five PO entries have commented-out contexts that remain in
MO; their Japanese translations agree, and the reader's text-only context
fallback supports them. All reported translated prose is present in MO, so
recompiling the current PO alone will not fix those lookup failures.

An isolated probe using the actual `MoCatalog::Translate()` implementation and
the bundled Japanese MO reproduced failed lookups for all nine sampled source
passages:

- `data/human/intro missions.txt`: lines 97, 110, 111, 118, and 119.
- `data/_ui/help.txt`: lines 102, 150, 152, and 197.

All nine returned English when given the original source. All nine had a
translation when their inline tokens were replaced with the corresponding
numbered markers. The probe also confirmed that the ship-name and credit
fragments resolve individually while their complete displayed strings do not.

The PO contains 267 keys with numbered markers; 68 contain markers numbered 2 or
higher. This indicates a broader audit is needed. These counts do not mean every
such entry fails: tab-only entries already work in many cases.

Temporary parsing results and the probe are under `build/localization-check`:
`screenshot-catalog-audit.json`, `audit-screenshots.ps1`, and
`screenshot-probe.cpp` / `.cmd` / `.exe`. The graphical game was not launched or
rebuilt for this investigation.

## Recommended repair order

1. Repair the catalog conversion so source keys contain the exact game text,
   including literal indentation and named tokens. Restore corresponding tokens
   in translated text using verified inline-tag mappings or source references.
   Alternatively, implement a mapping adapter in both directions. Blindly
   treating `{1}` as a tab is insufficient.
2. Translate help templates before expanding keybindings. Translate display-only
   substitution fragments and formatted destinations before inserting them into
   translated conversation and mission templates.
3. Replace assembled prompts, quantities, and generated headings with complete
   translatable templates, using plural lookup where appropriate. Keep shortcut
   markers separate from the translation key or handle them consistently.
4. Extract and translate the missing UI labels, job templates, outfit names, and
   descriptions. The current POT also misses many of these dynamic/C++ strings;
   `Abort` is an example present in POT but absent from the Japanese PO.
5. Regenerate MO and add regression tests using these exact early-game messages,
   including changed keybindings, substituted pilot names, and formatted prices.
   Then rebuild and repeat the screenshot scenarios with a fresh pilot, since
   already-generated mission text can persist in saved games.
