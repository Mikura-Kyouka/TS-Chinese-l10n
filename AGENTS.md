# Repository guidance

Build a Simplified Chinese localization for Tiberian Sun and Firestorm. Keep the original installations intact.

## Documentation

- Keep software license summaries concise. State the license, scope and source distribution obligations without highlighting individual permissions.

- Follow the component boundaries in LICENSE. Keep the EA disclaimer at the top of both READMEs and in LICENSE. Review licensing and provenance before adding third-party content. Keep upstream license texts separate from project summaries.

- Write agent and developer documentation in English. A Chinese translation is optional.
- Publish every player-facing document in both Simplified Chinese and English. Keep README.md and README.zh-CN.md linked and in sync, including limitations. Apply the same rule to installation, troubleshooting and release notes.
- Review this file at each milestone. Update it in the same commit whenever the workflow, constraints, verified findings or next checks change. Keep technical details in DEVELOPMENT.md.

## Working agreement

- Run modules from the repository root. Replace GAME in commands with the quoted path to the supported English game. Keep build code in tools/, unit tests in tests/, text and terminology in translations/ and preview selectors in config/. Resolve shared paths through tools/paths.py.

- Keep translations and frequently changed experiment settings in data files. Script changes may require manual security prompts. Do not change system protection settings. Use the configured Git author and committer. Commit each verified milestone locally with an English subject and English body and a final trailer of the form `Assisted-by: Agent (Model)` using the actual agent and model. Do not invent a model suffix. Leave publication to the maintainer unless requested.
- Stage specific files and review the staged diff, including `git diff --cached --check`. Keep game binaries, extracted catalogs, footage, screenshots, saves, local paths and third-party patch content out of commits. The sole screenshot exception is the eleven maintainer-approved README illustrations under docs/screenshots/. Check both displayed campaign titles against translations/campaigns.zh-CN.json before replacing the picker image. Keep the images out of patch and source ZIPs. Use ignored local/ for builds and disposable test copies.
- Preserve UTF-8 text and resource IDs. Check translation context and format specifiers. Run the relevant commands in DEVELOPMENT.md before committing. Verify internal links and bilingual coverage for documentation edits.
- Keep build validation separate from in-game observations. Record the game version, rendering conditions and remaining uncertainties. Never use the old trainer as the test launcher.

## Fonts

Keep GRAD6FNT prompt strokes at index 1 and their one-pixel shadow and rim at indices 2 and 3 within each 12×12 cell. Check mixed Nod objectives on bright terrain in game.

Keep TS_DIALOG_PAGES in disposable root previews only. The standard mounted page zdc0000 serves the 20 combo entries, 16 terrain labels shared across dialogs 101, 107 and 110 and nine rule, display and save labels. Keep the 30 fixed prompt labels on zdc0001 and share the Yes/No rows with dialogs 124 and 208. Preserve the formatted delete prefix in dlgsys and the 15 CP936 system messages and six native dialog 247 fields. Run tools.language_audit against a prepared copy. Keep multiplayer map names in English. Park the private title drafts until the maintainer resumes this work. Use the A–E checklist in PLAYTEST.md for grouped standard patch checks. Preserve map keys, ordering and player counts. Never treat color control 1290 as a plain native list. Run tools.dialog_pages against the supported game after page changes. Preserve the default atlas and check glyphs separately from native cache selection.

Keep the native Fusion Pixel BDF for offline briefing layouts and Source Han Sans for menu images. Check NOD1A and FSNOD03 at native resolution after spacing changes.

Use open fonts with verified redistribution rights for menu images, glyph atlases and subtitles. Keep the upstream license and copyright with each font. Document origin, version and modifications. Respect reserved font names when modifying fonts. Avoid silent system font fallback.

## Workflow

- Keep the [battlefield tooltip preview](DEVELOPMENT.md#battlefield-tooltip-preview) separate from sidebar prices. The maintainer confirmed FSGDI02 hover names at 1080p. Check Tiberium on a random map, fog, power totals and low power in game. Reserve string 255 alongside 685 and 686 in every prompt bank. The maintainer confirmed random-map labels and cameos at 1080p. Check bare support names separately from priced sidebar entries. Preserve native visibility decisions and map-specific names.
- Keep the [right-drag measurement logs](DEVELOPMENT.md#right-drag-timing-study) private. Ship RealTimeDrag=yes for ScrollMethod=0 only and honor the settings.ini opt-out. The maintainer verified consistent feel at speed five and maximum. Preserve edge scrolling and keep measurement code out of releases.

- Read [the handoff](HANDOFF.md) and [build guide](DEVELOPMENT.md#windows-patch-build). Only use the ModDB EA English 2.03 baseline. Use scripted checks first. Leave interactive tests to the maintainer unless requested. Prefer 1920×1080 borderless and compare 800×600 as needed.
- Stage the pinned cnc-ddraw gitlink before building. Follow the [fork workflow](DEVELOPMENT.md#movie-texture-preview). Stage all intended inputs, build from a clean checkout, compare the bundled source and run tools.verify_patch on ACP 936. Prepare bilingual releases/<tag>.md for tag drafts. For stable releases, align player ZIP names in both READMEs and both bundled guides. Use an unsuffixed tag for a non-prerelease draft. Leave publication to the maintainer. Ship neither Python nor original assets.
- Preserve the windowless TS-Chinese.exe entry, English Game.exe, shared root settings and private saves. Changes to game memory and Ares-style DLL injection are authorized only in disposable localization copies. Keep the old companion read-only. Never install the root experiment manifest in a player installation. Run tools.root_preview for routing changes and verify save isolation separately.
- Keep 2× scaling limited to full-screen movies. Leave menu geometry, child windows and mouse mapping unchanged. Repeat the [staging check](DEVELOPMENT.md#directdraw-staging-check) after compositor changes. Keep the seven guided test pages aligned and run Playtest.exe --check only in the private guided build.
- Run [local checks](DEVELOPMENT.md#local-checks) for affected content. Never distribute game copies, test maps or generated probes. Confine --campaign-wins to fresh previews. Preserve normal progression and the Firestorm SkipMapSelect flags. Do not change real key bindings or delete saves.

- Keep the [multi-page briefing](DEVELOPMENT.md#multi-page-briefing) private. Use --transition only in a new disposable preview. Repeated GDI1A reveal and the accelerated transition to GDI2A passed at 1080p. Check live repaint separately before broadening support. Do not put raw GBK in the native byte stream.

For direct mission tests use a disposable EA 2.03 copy. Test the separate TS-Missions.exe console with --check and keep TS-Chinese.exe windowless. Keep requests optional, single-use and limited to the 57 catalog entries. Verify mission playback, difficulty, restart, abort to the selector, ordinary launch and branch flags separately from synthetic checks. Skip startup movies only for explicit mission requests. Check config/mission-movies.json against EA PreMapSelect entries and preserve native Intro and Action clips. Verify config/mission-stages.json against the EA MAPSEL lists before tagging. Use the first matching branch for direct base starts only. Initialize the Firestorm stage on direct starts too. SkipMapSelect hides the UI but still validates NextScenario. The maintainer confirmed FSGDI02 to FSGDI03 after a fresh direct start at 1080p. Check Nod and restart separately. Never rewrite campaign tables to select a mission.

## Localization constraints

- Keep captions scoped to campaign dialogue and mission events. Do not add routine EVA, CABAL or repeating system alerts. Preserve the original 246 dialog encodings when extending multiplayer labels. Control 1290 passed expanded and collapsed checks. Check map selection next. Capture the game window directly on the maintainer PC because Print Screen opens Snipping Tool.

- Run tools.speech_review offline for speech triage. Keep local XCC descriptions and generated reports private. Never activate captions from text similarity or detached scripts.

- Keep tutorial references separate from speech indices. Both speech candidate files are offline only. Use --speech-probe only in private previews. Never infer audible timing from channel flags alone. Limit status masks to the two verified sidebar call sites. Check queue digits and special weapon states at the next live test.

- Use 火风暴, 弥赛亚 for Messiah, 救世主 for savior, 赛博格特种兵 for CYC2 and 升级中心 for GAPLUG in NOD10A and NOD12B. Keep protected terms intact across line breaks. Preserve blank JEEP and per-map name overrides. Keep 10px labels on the icons and retain SidebarCameoText and ToolTips.
- Keep paired .en.json and .zh-CN.json tracks and JSON line breaks. Validate timing against local movies. Preserve the Nod finale chant and GDI finale callbacks. Use current cues.inc identifiers. Keep all recordings private.
- Preserve native ASCII and the tagged private font bank. FSNOD03 uses all 118 extended slots and 14 rows. Preserve tutorial blanks 258 and 387, keep all 168 unassigned native prompts in English and use only config/speech-captions.json for separate battlefield captions and keep storm resources 685 and 686 separate. Keep dialog 163 control 1227 as a native CP936 list. Keep dialog-extra-slots.json paired with dialog-preview.json and preserve the 22 skirmish labels. Use direct GBK for campaign titles and native string 166 for empty slots.
- The maintainer confirmed FSNOD01 mixed-script alignment in both native fonts at 1080p. Keep these regression checks. Preserve ASCII bitmaps and widths. Verify NOD1A and FSNOD03 at 1:1 and compare the campaign build with the packaged output.
- Keep [per-message fonts](DEVELOPMENT.md#per-message-font-experiment) offline until message identity survives queue wrapping and redraw. IDs 39 and 292 share bytes across maps. Run tools.prompt_pages against the supported game. Batch interactive checks for the maintainer.
- Retain the mounted Chinese and verified executable checks for score and region pages. Validate config/region-keys.json against the game before tagging. Keep the MultiScore font separate and replace only its borrowed tagged SHP. Check skirmish totals, time and game number after a match. Check real text and numbers independently from font-bank logs.
