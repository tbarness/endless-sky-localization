# Ready-to-run Windows build

The tested localized Windows x64 build is packaged at `install/Endless Sky`.
Double-click `Endless Sky.exe` inside that folder. Select `日本語` with the
language control in Preferences. No test launcher or development tools are
required. The entire folder can be moved together to another location.

This package uses the normal Windows profile at `%APPDATA%\endless-sky`.
It does not migrate or modify the separate Japanese playtest profile at
`build/localization-playtest-ja`. Existing normal saves and preferences continue
to be used. Language selection therefore follows the normal profile's setting.

## Contents and translation scope

- The tested `build/clang-cl/Release-localized/Endless Sky.exe`.
- Its 13 third-party library DLLs and the 10 companion Visual C++ runtime DLLs
  from the installed x64 redistributable, version `14.51.36231`.
- All game data, images, shaders, sounds, translation catalogs, and fonts.
- Credits, licenses, keys, changelog, and `START HERE.txt` launch instructions.
- `SHA256SUMS.txt`, recording the packaged file contents.

The Japanese PO/MO includes the interface/tutorial repairs and dedicated entries
for all 694 source systems. All remaining English descriptions were left intact,
as requested. Existing Japanese and Chinese catalog sources, the template, and
fonts are included. The existing pilot-name IME limitation is unchanged.

The unit-test executable and Japanese test launcher are not included in this
normal package. They remain available in the development build folder.

## Packaging procedure

The existing Release targets were checked with CMake; Ninja reported no work
to do. The executable already contains the code used in the successful playtest,
so rebuilding it with different code was unnecessary.

From a Visual Studio x64 developer command prompt in the workspace, install with:

```bat
cmake --install build/clang-cl --config Release --prefix "install/Endless Sky"
```

The developer environment is needed for vcpkg's dependency installer to find
`dumpbin` and copy the third-party DLLs. The packaging session used the installed
Visual Studio CMake executable and recorded output in
`build/localization-check/package-install.log`.

The Visual C++ runtime DLLs were copied from
`C:/Program Files/Microsoft Visual Studio/18/Community/VC/Redist/MSVC/14.51.36231/x64/Microsoft.VC145.CRT`.
They are beside the game executable, allowing the packaged build to use them
without requiring Visual Studio on the destination machine.

This is a local modified build, version `0.11.2.0`, rather than an official
upstream release. The matching modified source and localization change records
remain in this workspace.

## Verification

All 7,408 resource files matched their workspace SHA-256 digests. The five root
documents and executable also matched their tested originals. All 24 packaged
binaries (the executable and 23 DLLs) passed x64 architecture and dependency
checks, including the presence of required Visual C++ runtime DLLs.

The packaged executable's version check returned exit code 0. Headless loading
from a different working directory without `--resources` successfully found the
packaged resources. Its parsing output matched the tested build after timestamps,
resource paths, and file-path quoting were normalized. Both parsing runs returned
exit code 1 for the same existing data warnings. Logs are
`build/localization-check/package-{version,load,baseline-load}-{stdout,stderr}.txt`;
DLL import details are in `package-dependencies.json` in that directory.
A Japanese smoke-test config there kept normal player settings and saves
unaffected. No additional graphical playtest was performed during packaging.

The existing game data has known unrecognized `confusion` objects and undefined
references. These warnings were already present in the tested build. The package
was checked against that build's parsing output, rather than changing that game
content during packaging. The previous test run passed all 101 C++ test cases
(80,710 assertions) and all seven Python catalog tests.
