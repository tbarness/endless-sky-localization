# Gettext integration changes

Recorded December 3, 2026.

The existing gettext-compatible catalog reader and main-menu language selector
have been connected to more of the game's displayed text. The game reads the
Japanese and Chinese `.mo` catalogs already present in `languages`, with English
as the fallback. This work extends the built-in reader; it does not introduce
GNU libintl or a new runtime DLL dependency.

## Existing support

Before these changes, `MoCatalog` could read binary gettext catalogs, including
contexts and plural forms. `Translations` discovered languages, loaded the
selected catalog, saved the selection, and selected matching fonts. The main
menu already provided a language button. Translation lookup was connected to
interface labels, but was missing from the general text rendering paths.

## Changes by area

| Files | Change |
| --- | --- |
| `source/MoCatalog.cpp` and `.h` | Added display-text translation with paragraph lookup, preserved newlines and indentation, and conversion between literal tabs and the catalogs' `{1}` notation. Empty lines cannot resolve to catalog metadata. |
| `source/Translations.cpp` and `.h` | Routed general lookup through the new display-text helper and added a revision counter that changes when a language is selected. |
| `source/text/Font.cpp` and `.h` | Translate before drawing, measuring, aligning, and truncating text. Added an option to bypass translation for text that must be displayed literally. |
| `source/text/WrappedText.cpp` and `.h` | Translate complete text before splitting it into words. Preserve the source text and rebuild cached layout after a language change. Draw and measure translated fragments without translating them again. |
| `source/TextArea.cpp` and `.h` | Invalidate cached text and rendered buffers when the translation revision changes. |
| `source/Interface.cpp` | Removed its separate lookup so interface text uses the shared rendering and wrapping paths. |
| `source/Conversation.cpp`, `source/ConversationPanel.cpp`, `source/DialogSettings.cpp`, and `source/Mission.cpp` | Translate conversation, dialog, and mission display templates before substitutions and phrase expansion can change their catalog keys. |
| `source/Edit.cpp`, `source/DialogPanel.cpp`, and `source/ConversationPanel.cpp` | Bypass translation for editable input and pilot-name fields, including cursor-width calculations. |
| `CMakeLists.txt` | Include `languages` and `fonts` in Windows and Linux installations and macOS bundles. |
| `tests/unit/src/test_moCatalog.cpp` and `tests/CMakeLists.txt` | Add and register regression tests for catalog lookup and the bundled starting-scenario translations. |
| `languages/README.md` | Document language selection, catalog paths, updating translations, and limitations. |

## Validation

- The focused catalog tests passed **34 assertions in 2 test cases**, covering
  both byte orders, context lookup, plurals, paragraph boundaries, indentation,
  missing translations, truncated input, and the bundled Japanese and Chinese
  catalogs.
- An isolated harness checked language switching, saved-choice restoration,
  revision changes, font-language selection, and English fallback. It used the
  actual translation code and catalogs with substitute filesystem settings and
  font-selection hooks; it did not exercise OpenGL font rendering.
- All changed C++ implementation files passed compiler syntax checks.
- `git diff --check` passed.

At this initial validation stage, the game executable was neither built nor
launched. Temporary validation
scripts and executables are under the ignored `build/localization-check` folder;
the catalog regression tests are part of the repository source.

## Windows Release build

On December 3, 2026, a Windows x64 Release build completed successfully using
Visual Studio's clang-cl compiler, CMake, Ninja, and the installed vcpkg
dependencies. The build includes the localization changes above.

Run `build/clang-cl/Release/Endless Sky.exe` from this checkout. Its required
dependency DLLs are alongside the executable, and the game finds the resource
folders in the checkout by searching its parent directories. Keep the executable
in that location when running this development build.

The executable's `--version` check returned exit code 0 and reported Endless Sky
0.11.2.0, compiled against and using SDL 2.32.10. The graphical game was not
launched; visual layout and gameplay behavior still need an in-game check.

To rebuild from an x64 Visual Studio developer command prompt in the repository
root:

```
cmake --build build/clang-cl --config Release --target EndlessSky --parallel 4
```

## Runtime behavior and limitations

The runtime reads `.mo` files. `.po` files are editable translation sources and
`.pot` is the template; editing either does not directly update the loaded
catalog. Compile an edited `.po` with `msgfmt`, then reselect its language or
restart the game. See [translation instructions](../languages/README.md).

Missing entries remain in English. If no context-free entry matches, text-only
lookup uses the first matching contextual entry; it cannot distinguish different
meanings without an explicit context. Previously generated mission text and log
entries stored in pilot files retain their stored wording after switching
languages.

Existing catalog contents and font assets were not edited. The changes have not
been committed to Git.
