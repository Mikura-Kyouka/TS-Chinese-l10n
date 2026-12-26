# Repository guidance

Build a Simplified Chinese localization for Tiberian Sun and Firestorm. Keep the original installations intact.

## Documentation

- Write agent and developer documentation in English. A Chinese translation is optional.
- Publish every player-facing document in both Simplified Chinese and English. Keep README.md and README.zh-CN.md linked and in sync, including limitations. Apply the same rule to installation, troubleshooting and release notes.
- Review this file at each milestone. Update it in the same commit whenever the workflow, constraints, verified findings or next checks change. Keep technical details in DEVELOPMENT.md.

## Working agreement

- Use the configured Git author and committer. Commit each verified milestone locally with an English subject and English body and a final trailer of the form `Assisted-by: Agent (Model)` using the actual agent and model. Do not invent a model suffix. Leave publication to the maintainer unless requested.
- Stage specific files and review the staged diff, including `git diff --cached --check`. Keep game binaries, extracted catalogs, footage, screenshots, saves, local paths and third-party patch content out of commits. Use ignored local/ for builds and disposable test copies.
- Preserve UTF-8 text and resource IDs. Check translation context and format specifiers. Run the relevant commands in DEVELOPMENT.md before committing. Verify internal links and bilingual coverage for documentation edits.
- Keep build validation separate from in-game observations. Record the game version, rendering conditions and remaining uncertainties. Never use the old trainer as the test launcher.

## Current checkpoint

The resource builder supports one English Language.dll. Its 33 translated entries pass local readback. The 2.03 test copy loads the rebuilt DLL, but its animated base-game menu stays English. Investigate GMENU.MIX and compare a known dialog control separately. See DEVELOPMENT.md for the local COM manifest test.
