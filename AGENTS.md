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
- Stage specific files and review the staged diff, including `git diff --cached --check`. Keep game binaries, extracted catalogs, footage, screenshots, saves, local paths and third-party patch content out of commits. The sole screenshot exception is the six maintainer-approved README illustrations under docs/screenshots/. Check both displayed campaign titles against translations/campaigns.zh-CN.json before replacing the picker image. Keep the images out of patch and source ZIPs. Use ignored local/ for builds and disposable test copies.
- Preserve UTF-8 text and resource IDs. Check translation context and format specifiers. Run the relevant commands in DEVELOPMENT.md before committing. Verify internal links and bilingual coverage for documentation edits.
- Keep build validation separate from in-game observations. Record the game version, rendering conditions and remaining uncertainties. Never use the old trainer as the test launcher.

## Fonts

Keep the native Fusion Pixel BDF for offline briefing layouts and Source Han Sans for menu images. Check NOD1A and FSNOD03 at native resolution after spacing changes.

Use open fonts with verified redistribution rights for menu images, glyph atlases and subtitles. Keep the upstream license and copyright with each font. Document origin, version and modifications. Respect reserved font names when modifying fonts. Avoid silent system font fallback.

## Current checkpoint

Run `py -3 -m tools.intermission GAME` for the [native page experiment](DEVELOPMENT.md#intermission-font-pages). Offline checks cover both selectors, score labels and briefings. Keep these drafts out of the release until page selection, reveal, overflow and restoration pass in game. The [score preview](DEVELOPMENT.md#score-preview) passed seven visible labels on GDI1A at 1080p. Keep quick victory confined to fresh test copies. Use --campaign-wins for all four opening maps and GDI2A in one copy. FSNOD01 went from results to a movie at 1080p as expected. Both Firestorm campaigns skip selection on missions 01–08. Test hover in the base game. The maintainer confirmed Phoenix and GDI third mission region switching at 1080p. Both pages loaded five times before GDI3B. Check long entry 803, base Nod, string 17 and visible briefing text after selection.

Keep the released launcher layout for now. The [root preview](DEVELOPMENT.md#root-executable-preview) loaded private rendering and language DLLs and root Blowfish in the real EA process without links. Never install its application manifest into a player installation. It affects direct English launches. Check visible Chinese content, saves and settings separately. Resolve English isolation before shipping.

Prefer scripted offline checks. Leave interactive comparisons to the maintainer unless requested. The maintainer selected 2× for full-screen movies only after the [1080p scale preview](DEVELOPMENT.md#1080p-scale-preview). Keep menus, mouse mapping and child windows unchanged. The maintainer confirmed automatic playback.

Build cnc-ddraw from the indexed third_party/cnc-ddraw submodule. Follow the [fork workflow](DEVELOPMENT.md#movie-texture-preview). Stage the gitlink before testing and verify the packaged source matches the build.

Use only the ModDB EA freeware SUN folder for new builds and playtests. See [game baseline](DEVELOPMENT.md#game-baseline). Keep the old companion and its address studies historical. Recheck the retimed Firestorm Nod council scene in game and check campaign selector sizing at 1080p.

Keep TS-Chinese.exe windowless in SUN and Game.exe English. Share root SUN.INI and KEYBOARD.INI through runtime routing. Keep Chinese saves private. Ship no Python or original game assets. Run tools.verify_patch GAME ZIP on ACP 936 after packaging. The maintainer confirmed menu, movie and battlefield entry at 1080p. Check settings persistence and save isolation in game next. Maintain TS-Chinese.txt and TS-Chinese.en.txt together. Reserve Playtest.exe for private developer builds.

Run tools.root_preview after routing changes. The maintainer confirmed menus, dialogs and battlefield prompts after the working directory fix at 1080p. Both language entries and settings persistence passed the dual-language playtest with shared cnc-ddraw. Check actual save isolation next. Keep the root layout private during evaluation.

For distribution use the [archive-independent build](DEVELOPMENT.md#windows-patch-build). Stage intended sources before packaging. Never upload a prepared game folder or local catalogs. Test cloud fixtures separately from real game data. Keep tag releases as drafts for the maintainer.

Use `py -3 -m tools.playtest GAME --name ts-zh-demo` after the runtime and native builds for [guided playtests](DEVELOPMENT.md#guided-playtest). Keep both PLAYTEST guides aligned with the launcher and verify its --check mode. Start Playtest.exe only in this private build. Keep generated game copies private.

Use `py -3 -m tools.movie_preview GAME --briefings --name campaigns-zh` for the [native campaign preview](DEVELOPMENT.md#native-campaign-briefing-preview). Keep glyph changes confined to the tagged private font bank. GDI1A to NOD1A via the menu and FSGDI01 passed. Check victory transitions, reloads and Firestorm Nod. The [native prompt build](DEVELOPMENT.md#native-battlefield-prompts) passed message 20 on GDI1A and NOD1A. Check unique Firestorm objectives and natural transitions next. Keep the 168 unassigned prompts in English.

For in-game subtitles use the [movie texture preview](DEVELOPMENT.md#movie-texture-preview) and launch its Game.exe directly. The pinned cnc-ddraw build reads its own verified English 2.03 movie clock. Keep the older companion separate. Check small video messages and Firestorm Nod.

Use 火风暴 for Firestorm. The 13 pairs listed in [HANDOFF.md](HANDOFF.md) passed offline checks. The 1,995-frame Benghazi clip now has 40 paired cues. The broadcast and warship clips passed offline checks. All base-game clips over 800 frames now have drafts. All 20 Firestorm clips longer than 150 frames have drafts. The installation montage has offline subtitles. Check the overlapping voices in SIZZLE1 around 22 seconds. Then prioritize automatic map selection in the companion. Keep the alternating chant in fs-nod-finale aligned with nod-return. Use JSON line breaks in captions. Literal backslash-n is rejected. The Nod prison, tracker and pursuit pauses were retimed from local audio. Check the five small video messages in game during final QA.

Prioritize cinematic subtitles. Run `py -3 -m tools.subtitles GAME` for frame and movie identity checks. Keep timed Chinese cues in translations/subtitles/ and original footage and audio private. The GDI intro clock was tested in game. The Firestorm GDI opening has an in-game spot check. Other tracks have offline coverage only. Run the archive-independent subtitle tests for every track before checking the local movies. Use the current cues.inc for log IDs because adding tracks can renumber them. Use 弥赛亚 for Messiah in Nod titles and dialogue. Keep 救世主 for savior. Keep both GDI finale callbacks aligned with the Umagon and Vega dam scenes. Track paired .en.json listening drafts beside .zh-CN.json and run tools.dialogue_review after timing changes. Keep the early layer initialization. Test actual composition with --verify-captions in the borderless GDI preview. All 46 GDI opening cues matched both ink and background samples at 1080p on a 4K desktop. Check the remaining short clips for late dialogue. Review broadcast names and check fullscreen compositing during final QA. The x86 companion detected GDI1A and opened its independent panel using Ctrl+Shift+B. Restrict scenario and movie clock reads to the verified English 2.03 child launched by the companion. The existing companion is read-only. The maintainer explicitly authorizes game memory writes and Ares-style DLL injection for localization in disposable game copies. Prioritize native briefing rendering over a separate window. See [DEVELOPMENT.md](DEVELOPMENT.md#in-process-localization).

Run native/build.cmd for offline surface checks. Repeat the [DirectDraw staging check](DEVELOPMENT.md#directdraw-staging-check) after movie compositor edits. See [live movie geometry](DEVELOPMENT.md#movie-geometry-in-english-203). Verify live briefing timing, faction colors and the campaign movie surface lifetime next. Keep single-map fonts as the fallback. See [native rendering notes](DEVELOPMENT.md#native-rendering-investigation).

Prioritize core functionality. Defer per-mission visual checks until final QA. Run `py -3 -m tools.runtime GAME` then `native\build.cmd` for the x86 renderer. Keep generated files and notices under local/runtime. The standalone DLL test covers the full catalog. Use the companion for the first game-facing display path. Do not treat offline routing as game integration.

### Unit names

Run the runtime build and native checks after name edits. The offline TIP/ lookup uses exact English names per map. Keep SidebarCameoText and ToolTips unchanged. Use native 10px [sidebar names](DEVELOPMENT.md#sidebar-names) on the icons. Check long labels, scrolling, the second column and Firestorm in game.

Run `py -3 -m tools.units GAME` after editing translations/units.zh-CN.json. Keep the local review catalog private. Preserve the unnamed JEEP entry and check Firestorm overrides separately. Keep 59 mission overrides in translations/mission-units.zh-CN.json separate from general names. Split maps at Digest, since names can precede Basic. Verify the renderer and check NOD3A and FSGDI05 in game. Never install the catalog as game rules.

### Single-map preview

Append `--direct-start` to the scenario command for isolated later missions. Never use this to test carryover. NOD10A showed 157 and the mixed-script briefing. FSNOD03 showed all three opening messages and the full briefing.

Use 1920×1080 for primary in-game checks and 800×600 for comparison. Confirm exit in the desktop session before restoring files. Sandboxed process lists can miss the running game.

Prefer cnc-ddraw borderless fullscreen for player-facing size checks. Compare the displayed window with native screenshots. Only the explicit `tools.scenario GAME FSNOD01 --pixel-latin` experiment may restyle used ASCII frames. Keep ASCII codes intact. GDI1A and FSNOD01 passed at 1080p. Check other screens sharing FULLFNT3 before changing defaults. Message 251 passed with GRAD6FNT aliases. Keep native ASCII frames intact in that font. Recheck FSNOD03 (117/118 slots) and fullscreen campaign selector scaling.

Run `py -3 -m tools.scenario GAME GDI1A` on ACP 936. Keep local/scenarios private. Use a fresh disposable copy for each ZIP. All 57 packages passed offline comparison. GDI1A showed message 20, pause controls and three numbered objectives together. FSNOD01 also showed the correct default save name. Always cancel save. Map switching remains unverified.

### Battlefield prompts

Keep Language.dll strings 685 and 686 separate from tutorial IDs. Preserve their shared GRAD6FNT slots at startup and on all 57 campaign maps. Check both storm warnings in game, starting with FSGDI01. Automatic movie scaling passed the maintainer's playtest.

Run `py -3 -m tools.tutorial GAME --bank` after message edits. Keep drafts for all 414 nonblank tutorial IDs. Preserve blank rows 258 and 387. Only 246 IDs were inferred from action 11. Check how the other 168 are triggered before assigning them to maps. The 45 isolated pairs pass offline readback, with 12 empty index entries. Never install the bank as a whole. Check GDI6B message 247 for clipping, GDI10A messages 229–230 for the preferred unit name and NOD10A message 157 against the infiltration target. Verify unique objectives and English fallback in game separately.

Run `py -3 -m tools.tutorial GAME` for the shared preview or append `--map GDI1A` for an isolated action list. Pair TUTORIAL.INI with ecache98.mix from the same output directory in a disposable copy only. Never overwrite existing archives. GDI1A message 20 and FSNOD01 message 251 displayed Chinese with GRAD6FNT.FNT in the shared build. Keep the 416 IDs and gaps intact. The four opening maps pass separate offline builds. Check these in game, including bright backgrounds, and verify inferred map ordering before relying on later missions.

### Campaigns and save names

Run `py -3 -m tools.campaigns GAME` on ACP 936 for both campaign selectors and the skirmish controls. Use direct GBK for Description and native string.166 for the empty save slot. Never apply the dialog atlas to these list rows. Check native cnc-ddraw screenshots, not scaled thumbnails. Run `py -3 -m tools.missions GAME --titles` for private mission INIs. GDI1A and FSNOD01 showed the correct default save names. Cancel save. Use the combined builder for titles with a briefing, never overlay INIs. Check save names in the single-map preview.

### Briefing bundle

Run `py -3 -m tools.briefing_bundle GAME` to verify offline map selection. Keep local/briefings.zip private. Runtime selection and restoration are still unverified.

### Baseline checks

Run `py -3 -m unittest -v` and `py -3 -m tools.menu GAME` with the supported English archive. Both main menus were tested with local/expand99.mix alone. Never overwrite an existing expansion archive in an installation. Keep menu testing separate from experimental DLL work. The 158 general translations pass resource readback only.

### Mission text and briefing proofs

Run `py -3 -m tools.missions GAME` to validate all 57 map titles against 56 briefing sections. Keep DLL summaries separate from full mission objectives. All 56 briefings have offline proofs. GDI1A, NOD1A, FSGDI01 and FSNOD01 have been tested in game. Use translations/terminology.zh-CN.json for preferred unit names and keep them intact across line breaks. Use 赛博格特种兵 for Cyborg Commando (CYC2). Use 升级中心 for GAPLUG in NOD10A and NOD12B based on map tags. Confirm both objectives in game. Preserve faction-specific transmission endings. Run `py -3 -m tools.briefing_preview GAME` after the mission index build. Preserve original faction artwork, single-color text, reveal timing and native buttons. Never distribute generated proofs.

### In-game briefing probes

The H/X control and NOD1A Chinese restatement worked via FULLFNT3.SHP. Use `py -3 -m tools.briefing_probe GAME --combined FSNOD01` to test one briefing with dialogs. Never overlay two separate ecache99.mix files. GDI green and Nod red worked with one shared extended font. Run `py -3 -m tools.briefing_probe GAME --bank` for 56 isolated offline pairs. FSGDI01 loaded numbered lines from MISSION1.INI. FSNOD01 passed combined testing. Check per-section selection. Never install the bank as a whole. Preserve ASCII in every package. FSNOD03 uses all 118 extended slots and 14 rows. Recheck both limits after translation edits. See the static briefing findings in DEVELOPMENT.md.

### Dialogs and skirmish

Keep the 22 skirmish labels separate. See the glyph budget in DEVELOPMENT.md before expanding any atlas. Run `py -3 -m tools.inspect_fonts GAME` to inspect the six bitmap font candidates. Six loose font overrides left @ visible in dialog 180. See DEVELOPMENT.md before further probes. The ecache99.mix experiment verified dialogs 180 and 148 share DLGSYSA/I.PCX. Select dialogs and exact string IDs through config/dialog-preview.json. The options preview uses 144 glyphs. Keep config/dialog-extra-slots.json paired with the selected controls. The maintainer confirmed the missing glyph fix in settings. The maintainer confirmed dialog 163 help and dropdown layering at 1080p in the root preview. Keep the native CP936 list for 1227 paired with the Chinese driver and preserve the atlas categories. Check long team descriptions and both palettes in the packaged build. Never reset or change real key bindings. Base-game pause, abort, load, save, delete and briefing resume labels were observed in NOD1A. Firestorm showed 空位 at native size. Do not delete actual saves. Run `py -3 -m tools.skirmish GAME` separately on ACP 936. Only test the paired outputs together in a disposable copy. Do not use the limited mapping for general text. Restore the English DLL after diagnostic runs. See DEVELOPMENT.md for the local COM manifest test.
