# Development and testing

## Battlefield tooltip preview

After v0.5.1-alpha, the mounted EA English 2.03 campaign build uses the final tooltip buffer from 0x647b90. Dynamic battlefield IDs 500–900 follow 0x47af20. Never inspect the underlying object to identify a hidden enemy. Translate the three generic strings (50–52) separately. Use exact map and name matches from ts-names.tsv for full 12px labels. Match the four Tiberium rules names case-insensitively in the final tooltip. The 1080p random-map capture shows TIBERIUM RIPARIUS by a blossom tree. This identifies the green mineral, not a unique tree object. Map-independent labels work even without a campaign filename. Unit overrides still require a recognized map.

Translate the final unrevealed terrain label (130) at 0x47afcc. For dynamic ID 999 only, match the exact two-line power format (249 at 0x5abd73) and copy both signed numbers from the final buffer using the ASCII digit strip. The two sidebar columns use IDs 1000–1511 at 0x5f6632. Type 0x1f returns the bare rules name at 0x5f4e89. Match only the seven exact support names ignoring case and reuse the full unit translations. Leave price formats, unknowns, nulls and fixed resources on their original paths.

The low power message (255 at 0x4bcdf7) enters the native message queue. Its four glyphs follow the storm warnings in weather.zh-CN.json. NOD3A uses all 118 prompt slots. Run tools.prompt_pages after changing these reservations.

The preview passes a blank local copy with minimum dimensions to 0x44e3b0 and uses 0x44e5b0 for the native box. Match the native tactical or sidebar surface and subtract its horizontal origin only for the ink. The x86 surface check compares rendered runs against the catalog. Run tools.runtime GAME then native/build.cmd for all 13,794 mapped names, including sidebar entries. The CI fixture has four rows. Non-campaign filenames use the 475 default rules rows, with expansion-only names resolved after base names. Reject conflicting translations across shared names. The maintainer confirmed hover names in the FSGDI02 preview at 1080p borderless with ToolTips enabled. Verify placement, green ink, long names, enemy visibility, clearing, map overrides and sidebar prices separately. The bounded tip-layout and tip-ink records in movie-upload.log only indicate code execution.

## Skirmish results

EA 2.03 MultiScore creates a FULLFNT3 face at 0x5685a9. The return address limits the separate skirmish bank to this constructor call. Leave owned or untagged fonts unchanged. Nine lookup sites cover the continue prompt, two game-number branches, time and five column titles. The same screen can appear in multiplayer. Do not translate player names. Run tools.verify_patch and check the resulting screen separately after a skirmish. Verify numbers and repeated matches as well as the campaign score.

The rules catalog already translates all seven Firestorm SuperWeaponTypes. DLL strings 682–684 and 687 are not evidence of a missing sidebar translation. Primary and Pri. still lack a confirmed display path.

## Right-drag timing study

The maintainer reported consistent right-drag feel at speed five and maximum in a private ModDB EA 2.03 GDI11A preview at 1920×1080 borderless, Direct3D 9, maxfps=60, maxgameticks=0, ScrollMethod=0 and ScrollRate=3 during dragging. Across 18 and 4 half-second windows containing right-button calls, the logic counter advanced at 62.6 and 1,288 frames/s respectively. Both runs exercised the compensation. The mouse paths differed, so these measurements establish activation and the maintainer assessed feel.

The game polls input during frame waits. The preview scales only the two right-drag axis commits returning to 0x5E9969 and 0x5E9991. Multiply native distances by elapsed seconds × 200, carry fractional distances separately per axis and clear them on reversal. Cap elapsed time at 25 ms and use one native step on a new drag or after a gap over 50 ms. Constant-input simulations agreed from 60 to 2,000 polls/s. The standard campaign build uses native/drag_live.h only after the supported executable and Chinese mount checks. It reads TS-Chinese/settings.ini once at startup. RealTimeDrag=yes enables compensation for ScrollMethod=0. Other methods keep native distances. The private counters and CSV logger are excluded. Run tools.release for the native timing tests and tools.verify_patch for installation and settings persistence. Check release, refocus, edge scrolling, alternate methods and RealTimeDrag=no in the packaged build.

## Campaign trigger and sidebar audit

Only config/speech-captions.json selects live captions. The initial 24 map and speech pairs use 29 drafts on seven maps. These are separate from action 11 and do not change the native tutorial table. For FSNOD08 speech 528 the short reinforcement line 402–403 matches the filename description more closely than 373–375. Leave the earlier guesses in the offline audit for comparison. NOD1A draft 16 conflicts with the map objective number and stays disabled.

Run `py -3 -m tools.runtime GAME` to check each selector against the supported maps. The build generates one-line masks from the offline font. Only the mounted Direct3D 9 campaign renderer checks the current index, matching cache and channel flags outside movies. These are playback hints. Drop the caption on a mismatch and cap a continuous match at eight seconds. Native checks exercise padded 640×400, 800×600 and 1920×1080 surfaces. Verify NOD1A speech 201 and FSNOD08 speech 477 at 1920×1080 borderless before trusting the timing. No live verification yet.

Run `py -3 -m tools.speech_review GAME MIXER --html` with the path to a local XCC Mixer executable as MIXER. The tool reads filename notes without executing the file. Keep the generated local/speech-review.html private. Never include the catalog in the repository. Without --html the tool writes JSON lines. The local catalog described 568 of 574 unique filenames, including all 281 referenced names. Different catalogs can change rankings.

Group continuation IDs before scoring. Compare English prompt text with each description using inverse document frequency weighted token overlap (Dice coefficient). Sort without looking at earlier assignments. Flag a top score of at least 0.70 or at least 0.40 with all two or more note tokens matched. Separate absent map references, competing assignments and prior mismatches. These thresholds are review heuristics. Prior scene matches informed normalization and are not independent listening evidence. In the local run 27 of 29 prior groups ranked first and 28 ranked within three. Of the remaining 116 IDs, 13 were prioritized, 9 conflicted, 14 lacked a reference for the best strong match and 80 had weaker clues. Check FSNOD08 trigger 0AC359F0 (action 80, speech 477) against 366–367. Compare speech 528 against both 373–375 and 402–403.

The linked dialogues cover 23 drafts. A further 29 drafts in `config/speech-scenes.json` have weaker map and speech associations in FSGDI05, FSGDI07 and FSNOD08. Local XCC Mixer filename descriptions helped identify scenes. No third-party catalog or audio is included. FSGDI07 requests 56-N006 for the second village reply. The more specific 55-N024 has no match in this scan. Check drafts 350–353 against playback.

For a disposable preview run `py -3 -m tools.score_preview GAME --prepared PREPARED --speech-probe` with the prepared source used by tools.root_preview. The mounted driver samples queue changes on surface ticks and appends monotonic milliseconds, pending ID, current ID and channel flags to speech-probe.tsv. Decode with `py -3 -m tools.prompt_trace GAME --observations LOG`. Bits 0–4 and 5–9 mirror channel bytes +0x1C and +0x1D for records matching the cached pointer. Polling may miss short transitions. The game also queries DirectSound at 0x4886D5. The probe neither waits on the audio lock nor captures sound. Build and synthetic decoding are checked, live timing is pending.

On ModDB EA English 2.03, action 21 (0x619F20) and team script command 24 (0x622E75) call 0x665800. The zero-based table at 0x711D14 contains 575 slots. Keep the numeric key even when filenames match. Slots 116 and 202 share a stem. The trace resolves 557 requests across 46 maps to 281 distinct AUD names. This covers only the paths listed below.

The offline pairs in `config/speech-candidates.json` require a map, trigger and speech ID. Command 39 sets the local flag used by the timed reply. All eight FSGDI07 candidates pass this check. Text remains inferred until listening. The engine filters requests and can discard duplicates. Pending slot 0x712610 moves to 0x712614 after the playback call at 0x665ACE. The latter can persist during a delay after audio ends. Verify audible start and end independently before using these values for subtitle timing.

Run `py -3 -m tools.prompt_trace GAME > local/trigger-trace.jsonl` from the repository root. On ModDB EA English 2.03 the 57 campaign maps contain 361 direct action 11 occurrences covering 246 tutorial IDs. The report also lists 432 action 21 and 83 action 32 occurrences and 125 paths through teams to script command 24 (102 from action 4, 19 from 7 and four from 80). Action 5 removes teams and is excluded. FSGDI02 scripts for 461 and 462 have no Script= reference and are reported separately. These are static references, including potentially disabled triggers. Event tuples remain raw. Only action 11 populates the tutorial field.

FSGDI07 has no direct tutorial action. Its two villages, mutants and mayor correspond by scene to drafts 343–346, 347–353, 354–358 and 359–365. The approach and reply scripts use command 24 with pairs 517/468, 518/483, 519/499 and 525/470. The replies test local variables 1–4 with event 13 values 15, 20, 20 and 30 respectively. Verify actual audio and timing before adding captions. Never trigger these drafts by matching numeric values.

The mounted campaign driver intercepts the formatted draw at 0x474A50 only for sidebar calls returning to 0x5F5488 or 0x5F55D2 through the two fixed formatter frames. The outer return address lies 0x228 bytes above the inner one. The status masks use the same 10px font as names and leave Language.dll unchanged. Check Ready and On Hold with and without a queue count, then Activated, Charging... and Release on special weapons. Placement and colors await a live check at 1920×1080 borderless.

Run modules from the repository root. Replace GAME with the quoted path to the supported English SUN folder. Keep original installations intact. See [current checks](HANDOFF.md), [building](#windows-patch-build) and [player testing](PLAYTEST.md).

## Game baseline

Use the EA freeware English 2.03 SUN folder linked in [README.md](README.md). Game.exe SHA-256 is `bb26c4c7ad134a6f21f936f11f128816b2489a1917ecb0aa0e302ca31e1c86d5`. Keep the installer and in-process renderer pinned to this build. Older companion instructions and observations for the 314b9a18 build are historical. CnCNet uses a different executable and archive layout.

The EA copy has two movie archives and 18 loose Firestorm maps. Validate the ordered map set before copying it privately. All 57 parsed campaign maps matched the previous build and all 57 subtitled movies passed identity checks. Never package maps. Use tools.playtest or the patch launcher for new tests.

## Direct mission launch

The optional TS-Missions.exe console reads IDs and CP936 titles from patch.dat in catalog order. It passes only catalog IDs and fixed difficulty values to the adjacent TS-Chinese.exe. It waits for the child before showing the list again. Use TS-Missions.exe --check for an interactive dry run. The release build pipes a sample session through both executables with --check, covering all four campaigns, invalid input, cancellation, direct entry and default difficulty without starting a game.

In a disposable ModDB EA 2.03 preview, try `TS-Chinese.exe --mission GDI3B --difficulty normal` and `TS-Chinese.exe --mission FSNOD03 --difficulty easy`. Accept the 57 IDs in config/campaign-prompts.json, with an optional .MAP suffix. Difficulty defaults to normal and also accepts easy and hard. Add --check for argument validation without launching the game. A plain launch removes any inherited mission request from the child environment.

The command line supplies a single child environment value. The mounted driver checks the game before installing optional selectors when the engine requests TIBSUN.MIX or BATTLE.INI, with the first surface unlock as a fallback. For the supported executable, 0x580285 runs the version and side menus. The caller above six saved stack words distinguishes the three menu paths. Return 100 or 101 for the version and 1 for New Campaign. At 0x4E20C3 find the campaign by its first map at +0x64 and addon at +0x2E8. Pass the real index to 0x4E2189. Difficulty is the original slider position 0–2 at 0x7E4724. At 0x5DB170 substitute the requested filename once for the call from 0x4E2D49. Keep the intro flag and campaign index. No persistent mission selector or campaign file edits are needed.

The design was checked against the [CnCNet client](https://github.com/CnCNet/xna-cncnet-client/blob/HEAD/DXMainClient/DXGUI/Campaign/CampaignSelector.cs), [TS spawner](https://github.com/CnCNet/ts-patches/blob/HEAD/src/spawner/spawner.asm) and [YR spawner](https://github.com/CnCNet/yrpp-spawner/blob/HEAD/src/Spawner/Spawner.cpp). No spawner code or binary is bundled.

Campaign builds test 171 synthetic requests, including mismatched campaigns and repeated consumption. Release checks exercise valid and malformed CLI options. These checks do not run the menu. At 1920×1080 borderless verify version, movie, briefing, actual map, difficulty, restart and progression separately. Check movie-upload.log for mission-menu, mission-campaign and the requested filename. Earlier mission flags are not reconstructed. The maintainer reached GDI3B and FSNOD03 in the first selector build. Both logs showed a 130-frame logo and a 91-frame title.

For selected missions only, check two mission-skip entries. The player at 0x563670 bypasses the logo from 0x4E07CC and the matching edition title from 0x57FEDA or 0x57FF3F. The call at 0x5DB31A plays the campaign opener before reading the selected map. After a successful load, return menu action 0 at the next top-level menu only. The game maps it to action 6 and shuts down via 0x4E2DEE. Verify cancel, restart, confirmed abort back to the console, and a fresh ordinary launch with the original movies and menus. The 1080p logs confirmed both startup skips and the quit action. Direct starts of GDI3B, GDI1A and GDI10B all showed the 2716-frame INTR0 video.

Only during the first selected load, route that campaign call to the incoming PreMapSelect movie listed in config/mission-movies.json. Keys are predecessor maps, not targets. The 50 direct transitions cover shared branches. Preserve all four openers and let GDI9B, GDI9C and GDI9D play their own Action without the campaign opener. For direct starts in either game, config/mission-stages.json supplies the zero-based MAPSEL stage. After a successful matching load, initialize the scenario word at +0x1E48 and restart snapshot at 0x7A2ED0+0x40. The mission counter at +0x7F8 is separate. For repeated maps use the first listed route, leaving previous flags unset. The original failure was GDI11A returning to GDI2A. Both GDI28 and GDI29 lead to GDI30 (GDI12A). Verify a fresh GDI11A start and restart, not an old save. Firestorm uses the ordered lists in expand01.mix. Even with SkipMapSelect=yes the game calls 0x553650 and matches NextScenario against the current stage. The first stage only accepts mission 02. The maintainer saw an error after the transition movie and the FSGDI01 opener on a direct FSGDI02 win. On EA 2.03 at 1080p borderless, the accelerated FSGDI02 direct start logged stage 1 and FSGDI03 font banks. The maintainer confirmed entry into FSGDI03. Restart and Nod remain separate checks. Verify_patch checks all 16 outgoing links against the loose maps. Verify_patch checks the source fields on EA 2.03. Check GDI_M03.VQA (581 frames) for GDI3B and GDI_M10A.VQA (1077 frames) for either GDI10 variant. Branch assignments still need live confirmation.

## Windows patch build

The Windows Actions workflow runs tests on pushes, pull requests and manual runs. Pushes and manual runs upload the ZIP and SHA-256. For each v-prefixed tag, prepare bilingual releases/<tag>.md before tagging. A tag push creates a draft using that file or generated notes if absent. Hyphenated versions are marked as prereleases. Inspect the artifact and test an extracted copy before publishing manually. The workflow needs read access for builds and contents write access only for the draft job.

To reproduce on Windows, use a clean checkout with the [graphics prerequisites](#movie-texture-preview), the VS x86 tools, .NET Framework compiler and Python 3.13.12. Initialize the pinned driver with `git submodule update --init --recursive`. Run:

```powershell
py -3 -m unittest -v
py -3 -m tools.dialogue_review
py -3 -m tools.release v0.5.1-alpha
py -3 -m tools.verify_patch GAME local/dist/TS-Chinese-v0.5.1-alpha.zip
```

Run the last command privately on ACP 936 with the ModDB baseline. It prepares a disposable copy twice with an empty PATH and compares localized outputs with the developer builders. Keep game data out of CI.

Stage all build inputs before packaging. The workflow builds x86 binaries and compiles project text, glyphs, menu masks, briefing and tutorial banks into patch.dat without game files. config/campaign-prompts.json stores map selectors and action IDs. Check them against the game after map changes. Publish the matching -source.zip with the player ZIP and both checksums. The source bundle includes the indexed driver archive as cnc-source.zip.

On first launch the x86 .NET helper verifies the EA files, combines the precompiled changes with local images, tables and Language.dll, then installs a small private runtime in TS-Chinese/game. Only this child receives TS_CHINESE_REDIRECT. The campaign driver routes selected game reads to SUN and merges wildcard searches. SUN.INI and KEYBOARD.INI are shared. Saves and localized overrides stay private. Always start through TS-Chinese.exe. A clean upgrade requires moving the previous TS-Chinese directory aside.

The maintainer confirmed menus, movies and battlefield entry at 1920×1080 on the EA preview. The synthetic routing probe checks settings writes, resource enumeration and save isolation. Verify settings and saves separately in game.

### Campaign graphics in v0.4.0-alpha

The campaign driver compiles score.inc and hover.inc alongside the existing renderer. Installation requires the verified EA executable and a mounted Chinese resource directory. The English entry does not enable these hooks. config/region-keys.json contains only 32-bit lookup keys. The build checks that any shared key maps to identical text. tools.verify_patch checks the EA call sites and regenerates the keys from the game, comparing archive-free and local include files byte for byte. Keep the filename and caller checks when extending coverage.

## Guided playtest

This private guide launcher does not mount the release resource directory. Use the actual player ZIP for the optional region and score checks.

Prepare the [graphics prerequisites](#movie-texture-preview) and use Windows with ACP 936, the .NET Framework 4 compiler and a working English 2.03 installation including Firestorm. From the repository root run:

```powershell
py -3 -m tools.runtime "GAME"
native\build.cmd
py -3 -m tools.playtest "GAME" --name ts-zh-demo
```

Use a fresh name for each build. The launcher embeds [Chinese](PLAYTEST.zh-CN.md) and [English](PLAYTEST.md) guides with seven corresponding sections. Preserve the numbering when editing. Only the generated Playtest.exe is needed as an entry point. Keep the game subfolder intact and private. The build removes redundant copies of the older companion from its new output. Do not distribute the folder as a patch.

Run `local\ts-zh-demo\Playtest.exe --check` for a file check and an in-memory report test across language switches. The GUI launched the campaign preview at 1920×1080 and re-enabled launch after game exit. Feedback is session-only until manually exported. The launcher does not collect logs or send reports. Test the save dialog and other display scales separately.

## Repository layout

| Directory | Contents |
| --- | --- |
| [translations](translations/) | Simplified Chinese text and terminology. The general DLL catalog is [zh-CN.json](translations/zh-CN.json). |
| [config](config/) | Dialog and battlefield preview selections. Catalog filenames in the dialog profile are relative to translations/. |
| [tools](tools/) | Python build and inspection modules, shared paths and the local game manifest. |
| [native](native/) | Launcher, renderer, resource routing and native checks. |
| [tests](tests/) | Unit tests discovered from the repository root. |
| [fonts](fonts/) | Pinned font files and their upstream notices. |
| [LICENSES](LICENSES/) | License texts for project contributions. |
| `local/` | Ignored output, private extracts and disposable game copies. |

## Contributing

Read the [component licenses](LICENSE) before submitting changes. Submit only material you have the right to contribute under the applicable terms. Code, tests and build configuration use GPL-3.0-only. Documentation and original localization content use CC BY-NC-SA 4.0. Keep executable logic separate from translation data. Record the source, author, version, license and modifications for third-party additions.

Keep game-derived previews and extracted data in ignored `local/`. Review staged files for game assets and personal information. For a binary release of covered software, provide the corresponding source under GPLv3 and retain applicable notices. Check the [C&C modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq) separately for game-related distribution.

## README screenshots

Nine approved PNGs in docs/screenshots/ show playtest captures. The six 640×400 images cover the selector, keyboard, two briefings, region map and results. The remaining three are lossless crops of 4K desktop captures of captions, the sidebar and battlefield messages. Check all visible text and remove personal information. Keep originals private and gallery files outside both release ZIPs. The project licenses do not cover game artwork.

## In-process localization

The maintainer authorizes runtime memory changes and Ares-style DLL injection for Chinese localization. Keep original installations intact. Test in disposable copies and verify the target game build before applying changes. The existing companion reads its own verified child process. Its read-only behavior is specific to that implementation.

### Movie texture preview

Run the native build first. After building the driver, run the [DirectDraw staging check](#directdraw-staging-check) before launching the game. On Windows with ACP 936, Git, Visual Studio x86 C++ tools, MSBuild and a Windows SDK, run `git submodule update --init --recursive` and then `py -3 -m tools.movie_preview GAME`. Keep local/movie-driver reserved for generated files. The build extracts the indexed third_party/cnc-ddraw commit into that directory and links native/movie_upload.cpp using the Movie or Campaign MSBuild option. The source ZIP in the patch is the archive used to build the driver. Keep both MIT notices for cnc-ddraw and Detours.

The [fork branch](https://github.com/Mikura-Kyouka/cnc-ddraw/tree/ts-l10n) starts at upstream 7.1 (541b5de). For driver changes, work on ts-l10n inside the submodule, commit there and stage the gitlink in the parent before testing. Uncommitted driver edits and branch tips are ignored. Ensure the pinned commit is available on the fork before publishing the parent. Avoid submodule update --remote for reproducible builds.

### Automatic movie scaling

In regular builds the verified player must report a centered 640×400 frame on a 16-bit texture of at least 1280×960. Double the movie before checking for dialogue. Keep 80 pixels below the image for captions. Check for movie-2x in movie-upload.log. No hotkeys or mouse adjustments are required. The DirectDraw test covers pixel replication, padded rows, caption placement and fallback for small screens, off-center frames and small video messages. Verify continuous playback, transitions and menu restoration in game. Keep StretchMovies disabled.

### DirectDraw staging check

After native/build.cmd, create a fresh ignored directory under local/ and copy ddraw_check.exe and ts_l10n.dll from local/runtime plus the built local/movie-driver/bin/Release/ddraw.dll and config/playtest-ddraw.ini renamed to ddraw.ini. Run .\ddraw_check.exe inside that directory. Keep these files private. The test uses an invisible window, normal cooperative level and three system-memory offscreen surfaces. It does not launch Game.exe.

### Native campaign briefing preview

After preparing the movie texture preview toolchain, run `py -3 -m tools.movie_preview GAME --briefings --name campaigns-zh`. Launch Game.exe directly. The optional cnc-ddraw surface unlock callback selects the current map in the verified English 2.03 process. It updates only the reserved 50,976 bytes of glyph pixels in the generated tagged FULLFNT3 resource in the MIX cache. The original 71,960 bytes include the updated extension frame descriptors. ASCII remains intact. A 57-entry directory maps scenario names to 56 banks of 118 three-phase tiles. The game handles measurement, drawing and timing. The same build includes the shared tutorial table and a separate tagged GRAD6FNT resource.

### Mixed-script alignment

At 1920×1080 on the ModDB EA 2.03 borderless preview, the GDI1A screenshot showed native capitals ending two rows above the Chinese baseline. Set the extended FULLFNT3 top to 2 in all three phases. The original ASCII frames and 20-pixel line pitch stay intact. The NOD1A and FSNOD03 native frame checks cover all seven and fourteen rows respectively.

In the FSNOD01 prompt, CABAL ink occupied rows 1–7 while Chinese occupied 1–11. Rotate only the empty first CJK row to the bottom, including both storm warnings. Increase printable ASCII top offsets by one in the campaign GRAD6FNT. The two ink centers now coincide at row 5. Preserve the 12-pixel cell, widths, pixel data and descenders. Apply the same relative offset on the player machine because the CI template lacks the original metrics. The maintainer confirmed the corrected prompt and briefing in the normal FSNOD01 preview on ModDB EA 2.03 with cnc-ddraw at 1920x1080. The packaged resources matched tools.verify_patch. English-only controls and multi-page repaint still need separate checks.

### Multi-page briefing

Run `py -3 -m tools.briefing_pages GAME` for read-only checks. On EA 2.03 the text, slot assignment and three-phase glyphs for all 56 briefings match the current layout. A synthetic 12-row screen exercises 252 distinct characters across three pages. These checks do not run the game.

For a private live build append `--prepared SUN`, where SUN is an already initialized disposable player copy. Run the printed TS-Chinese.exe at 1920×1080, enter base GDI mission 1 and choose View Briefing. The test replaces only the new copy's GDI1A briefing with three paragraphs selected in config/briefing-pages.json. It uses 156 distinct glyphs over 14 rows. Check wide-select, wide-reveal and wide-redraw in movie-upload.log. Compare the first line and last sentence visually. This test does not change normal patch builds.

The private build runs briefing_pages_check.exe before compiling the driver. It exercises the C++ selector with a synthetic tagged font and checks the chosen page for all visible prefixes on three openings, including reflow and a changed palette. It does not call the game draw routine. The current fixture passed 135,844 selections.

Append `--transition` to the same command to change only the fresh copy's GDI1A victory event. The delay comes from config/briefing-pages.json (35 game seconds). Open the briefing twice before victory. After selecting Phoenix, open the normal GDI2A briefing. Check for a new wide-select and both wide-reveal banks on each opening, then brief-GDI2A.MAP and wide-original. A wide-miss means an unexpected draw caller, index or byte. Only wide-redraw proves that the game requested repaint through the observed path. On ModDB EA 2.03 with cnc-ddraw at 1920x1080, the maintainer confirmed both openings and the next briefing displayed correctly. Each GDI1A opening selected 318 bytes and revealed banks 0 and 1. After GDI2A loaded, two wide-original events confirmed the normal path. No wide-miss or wide-redraw appeared. Live repaint remains unverified. Do not infer normal carryover from this accelerated test.

The EA constructor call at 0x5C0622 installs the derived animation table at 0x6D47BC. The width calculation at 0x572432 masks to eight bits. Decode GBK before recognizing separators and keep a byte per character plus a page index. Each page preserves ASCII and uses the same 12px extended glyph metrics. Match the full nonspacing byte sequence after native wrapping and associate the page indices with the actual text. Only a tagged private copy of MSFont gets a custom draw entry. At return address 0x56D0DD the current glyph is EDI minus one. At 0x56D324 the repaint index is EBP. The prototype forwards to the original 0x5724D0 with a selected private font. It assumes one active test briefing. It does not implement a general GBK renderer.

### Native battlefield prompts

tools/tutorial_live.py assigns shared message characters first so all maps using an ID agree on its bytes. The remaining 118-slot budget is filled per map. The 14,796-byte font prefix retains ASCII. Each bank stores 16,992 bytes of 12×12 pixels. Keep the 57-entry prompt directory independent of the 56 briefing banks. The selected prompt and briefing indices can differ.

### Ion storm warnings

The EA English Language.dll has the approaching and active ion storm warnings in string resources 685 and 686. The combined build reserves eleven shared GRAD6FNT slots for translations/weather.zh-CN.json before assigning tutorial slots. The initial font also carries these glyphs before any map is detected. Validate the CP936 bytes of the generated DLL against every map bank. Both resource strings passed offline readback. Check FSGDI01 after the opening movie for actual font choice and timing. Do not assume skirmish loads a campaign bank.

## Intermission font pages

Run py -3 -m tools.intermission GAME on the ModDB EA 2.03 baseline. This read-only analysis builds pages in memory.

The base MAPSEL data contains two blank entries (GDI00 and NOD00) and 62 nonempty Description references to 38 Language.dll strings (768–804 and 854). Phoenix is 769. Firestorm uses 16 inline GDIBRIEF and NODBRIEF sections, 02–09 per side. Their text differs from mission briefings. Both configurations specify TextRect=92,322,332,78. Check wrapping, scrolling and reveal independently of glyph capacity, especially string 803.

The score screen reads strings 18, 20, 19, 21, 23, 263, 22 and 17 in that order at 0x5E37D7 through 0x5E4A31. Its small font at [ebp+0x0C] is constructed at 0x5E3505 using FULLFNT3.SHP. Leave BIGFONT and numeric fields alone. Score width and drawing at 0x5E6AA0 and 0x5E6B58 and MSFont at 0x572432 mask to eight bits and clamp byte minus 33 to 0..216. The original file contains 648 frames, so avoid the upper endpoint. Increasing the SHP frame count alone cannot address more characters.

The prototype appends three Fusion Pixel frames per unique glyph and swaps 72 bytes of frame metadata per active slot. It verifies all three colors, byte round trips and restoration of the original file prefix after every page. The 55 selector and score pages need 757 glyphs (116 of 118 slots at peak). Including 56 briefings needs 942 glyphs and 406944 additional pixel bytes (118 slots at peak). This expands the shared repertoire only. The existing live bank has a different layout.

### Score preview

After building the runtime and preparing a disposable player SUN, run `py -3 -m tools.score_preview GAME --prepared SUN --quick-win`. Only the new copy receives a loose GDI1A.MAP with a short elapsed-time condition on the original victory action. This affects both entries in that copy. Use TS-Chinese.exe, base GDI, first mission. Omit --quick-win for normal play. Without --prepared the command only checks the original executable, catalogs and generated glyphs.

Use --campaign-wins instead of --quick-win to test GDI1A, GDI2A, NOD1A, FSGDI01, FSGDI02 and FSNOD01 together. The builder checks config/quick-win.json against the original events and actions before writing. It accepts only unchanged loose Firestorm maps in a fresh root preview. These overrides affect both languages. Never distribute this folder. For the base GDI branch test, finish both accelerated missions, then alternate the two targets (GDI04 and GDI05, strings 770 and 771) and return to the first before entering the next briefing. Look for changed glyphs or stale lines. Check the other three campaigns independently. On the 1080p EA 2.03 preview, the FSNOD01 log recorded all seven visible score calls and the FSNOD02 font banks, with no hover call between them. The maintainer saw the results followed directly by a movie. The original FSNOD01 sets SkipMapSelect=yes and NextScenario=FSNod02.map. Both Firestorm campaigns set SkipMapSelect=yes on missions 01–08. The 16 inline descriptions have offline coverage only. Preserve the original progression and use base GDI for live hover tests.

The campaign driver selects a private copy of the tagged small font only on the non-owning lookup returning to 0x5E6E10. The shared font and large numbers stay untouched. Match each resource by both ID and score caller. The private page remains valid for delayed drawing. At 1080p on ModDB EA 2.03 the quick win reached the GDI results screen. A native screenshot showed seven translated labels with intact numbers and faction names. String 17 was not observed. Check Nod, Firestorm and normal progression separately.

The hover path at 0x5543F7 passes the description from [ebx+0x10] and MSFont from [esi+0xB4] to 0x56C6F0 before measurement. The same score preview now covers region descriptions. The driver compares fingerprints of the English text after ignoring whitespace and @ separators. The loader wraps English in place at 0x553F0C. The 54 entries yield 53 distinct fingerprints because the two Firestorm finales share text. Unmatched descriptions keep their original text and font.

The selector compiles 754 unique glyphs into a shared pixel pool. Each region retains a separate MSFont view and SHP storage so delayed animation draws cannot see the next region's page. Use the original palette, native line feeds and the game's reveal and scroll code. Verify widths against the phase 2 frame width plus one pixel and eight pixels for spaces. The standalone score check now also rebuilds and verifies the hover data in a temporary folder.

On the EA 2.03 root preview at 1920x1080 with cnc-ddraw and ACP 936, the maintainer confirmed Chinese text for Phoenix (769). Native screenshots showed the first and last lines during progressive reveal. The log showed three selections and a transition to the GDI2A briefing bank. In the revised preview the maintainer confirmed multi-region selection after GDI2A. The trace alternated 770 and 771 five times each without a text or font miss, then loaded the GDI3B briefing bank. This confirms switching between pages of 33 glyphs each. Check long entry 803, base Nod colors and visible briefing text separately. Do not infer natural carryover from quick victory.

## Root executable preview

Developer experiment only. Build the campaign driver and native fixtures with tools.release. Run `py -3 -m tools.root_preview` for the synthetic routing check. The fixture needs /manifest:no to match the external application manifest used by the EA game. Then run `py -3 -m tools.root_preview --prepared SUN` with a trusted disposable SUN folder already prepared by the current player ZIP. The builder creates another isolated folder under local. Launch its printed TS-Chinese.exe only. The diagnostic launcher logs selected module paths in TS-Chinese/modules.log.

The dual-language experiment removes Language.dll from the assembly. Only the Chinese child with the expected working directory selects the private language library for the bare EA request. Direct starts keep root Language.dll. Both launches still load cnc-ddraw and ts_l10n.dll. The direct launch skips movie localization, scaling callbacks, campaign glyph changes and sidebar translation. It does not restore system DirectDraw. Never swap manifests around process startup.

The synthetic check launches English, Chinese and English again. It checks the selected library path, shared settings readback and distinct same-name saves. On EA 2.03 at 1080p, the direct process loaded root Language.dll and the Chinese process loaded TS-Chinese/Language.dll. Both used the private driver. The root SUN.INI contained updated volume values without a second SUN.INI in the patch folder.

The maintainer confirmed both entry languages and settings persistence after restart. For a manual comparison, use a fresh prepared preview and start Game.exe first, then TS-Chinese.exe, closing each before the next. Compare both menus, dialog fonts and subtitles. Change volume and check it on restart. Check save isolation with disposable saves only. Keep the previous player layout until verified.

## Local checks

Run the [release checks](#windows-patch-build) on a clean tree. For standalone native checks run `py -3 -m tools.runtime GAME` and `native\build.cmd`. Run the relevant modules below for translation changes. Keep standalone probes in separate disposable folders. Never overlay two generated archives with the same name.

| Change | Modules after `py -3 -m` |
| --- | --- |
| Main menu and dialog text | `tools.menu GAME`, `tools.campaigns GAME`, `tools.skirmish GAME` |
| Names and overrides | `tools.units GAME`, then rebuild the runtime |
| Campaigns | `tools.missions GAME`, `tools.briefing_preview GAME`, `tools.briefing_probe GAME --bank` |
| Battlefield prompts | `tools.tutorial GAME --bank` |
| Results and campaign regions | `tools.intermission GAME`, `tools.score_preview GAME` |
| Movie cues | `tools.dialogue_review`, `tools.subtitles GAME` |

## Unit and building names

Run `py -3 -m tools.units GAME` to compare the five type lists including SuperWeaponTypes in the pinned archives and write a private bilingual review index to `local/units.json`. List numbers can repeat. Use object IDs as keys. The two base catalogs agree on 243 IDs. The Firestorm layer adds 29 and changes two existing names. ABAN02 has a spelling change with the same Chinese rendering. CA0016 has a separate translation in the firestorm object. JEEP has no Name field in either catalog.

The missions object contains 59 different Name assignments across 28 maps relative to their base or Firestorm defaults. Apply translations/mission-units.zh-CN.json only for the matching map and object ID. For example, SLAV represents Hassan in NOD3A and a priest in FSGDI05. The scanner splits the pinned archives at each Digest section because overrides can precede Basic. Map IDs still rely on inferred catalog order. All 57 action lists matched the previous scan. These checks cover the catalog and GBK encoding only. Runtime precedence and rendering remain unverified.

### Sidebar names

Only the campaign graphics build enables the sidebar label hook. The verified English 2.03 game thread installs it through the Detours code already linked by the pinned graphics build. The label routine at 0x5f66e0 takes a name, a point relative to the sidebar clipping rectangle, the rectangle and a width. Draw the Fusion Pixel mask on the sidebar surface before the game adds status indicators. Preserve the native path for disabled labels, unknown maps and names, or names that cannot fit one 60-pixel line. The price formatter and rules stay untouched. At 1920x1080 in the borderless Direct3D9 preview, GDI1A showed the power plant, refinery and barracks labels at the bottom of their icons with SidebarCameoText and ToolTips enabled. The power plant retained its price and Ready status. The other column and scrolling still need checks.

## Single-map preview

For later missions, run `py -3 -m tools.scenario GAME NOD10A --pixel-latin --direct-start`. The separate ZIP under `local/scenarios-pixel-direct/` redirects the matching campaign's Scenario row. Without pixel fonts the directory is `local/scenarios-direct/`. Choose the normal campaign entry for that side. Use a disposable copy and stop after the selected mission. Prior campaign flags and carryover units may be missing.

Run `py -3 -m tools.scenario GAME GDI1A` on ACP 936. Replace GDI1A with the target map ID. Each private archive in `local/scenarios/` contains the dialog DLL, ecache99.mix, both campaign selectors and one mission INI with localized titles and one selected briefing. The 45 maps with text actions also include TUTORIAL.INI and ecache98.mix. Start each test from a fresh disposable copy so the other 12 maps cannot inherit stale messages. Keep the original DLL and restore it after testing. Never publish these archives.

## Battlefield messages

Run `py -3 -m tools.tutorial GAME --bank` to rebuild all isolated pairs. The private local/tutorial/index.json lists message IDs and glyph counts for 57 maps. The 12 entries with no detected display-text actions have empty lists and zero glyphs. Do not reuse another map's pair for them. The 45 nonempty sets cover 246 distinct IDs, with 109 glyphs at most (NOD3A). Each table was compared with the English original and only the selected IDs changed.

Firestorm accounts for 80 distinct IDs across 13 nonempty sets, with 105 glyphs in FSNOD03. Preserve the five separate power plant counts in messages 412–416. The catalog covers all 414 nonblank rows. ID 258 contains one space and ID 387 is empty. Keep both unchanged. The 168 drafts outside the action scan passed individual offline pixel font builds and readback. Their runtime use and automatic switching remain unverified. Preserve dialogue continuations across IDs, including 319–320 and 336–338.

### Per-message font experiment

Run `py -3 -m tools.prompt_pages GAME` for a read-only comparison with the campaign build. The ModDB EA 2.03 dispatch at 0x619134 indexes 105 actions starting at one. Only action 11 points directly to 0x619943. That handler reads the ID at +0x40, looks up the tutorial table at 0x7E2440 and calls the message queue at 0x572FE0. This establishes a path for 246 IDs across 57 maps. It does not prove the other 168 are unused. IDs 269 and 270 are absent. Preserve the blank values at 258 and 387.

The experiment stores 774 prompt glyphs once and retains 11 storm glyphs in the template. Each line has an ID, encoded bytes and its own slot bindings. The largest of 414 lines needs 44 of 118 slots including storm reservations. Offline checks compare every glyph against the source masks and the 246 assigned encodings against the shipped layout. They also verify that unassigned English and blank rows remain unchanged. Adding a single unassigned draft to an existing map would exceed capacity in 173 of 9,576 hypothetical pairings. This is a capacity check, not trigger evidence.

NOD7B message 39 and FSNOD05 message 292 encode different text with identical bytes under their respective map fonts. The queue scans 14 storage slots at 0x573331. It copies the line into a 162-byte buffer, stores the pointer at +0x30 at 0x57339A and recursively queues wrapped text at 0x57343B. Drawing reads +0x30 at 0x64D17E. The original text address alone cannot track the line. A Python model checked 6,433 possible two-part splits with buffer reuse. It supplies identity explicitly. Live identification, expiry and redraw still need verification. Never select a font by text bytes alone. The current player still uses map-specific banks.

## Campaign selector experiment

Run `py -3 -m tools.campaigns GAME` on ACP 936. Keep local/campaigns private. Test BATTLE.INI, BATTLEFS.INI, Language.dll and ecache99.mix together in a disposable copy. Restore the English DLL and remove the three overrides afterward. The builder changes Description values in the supported battle lists and checks their CP936 readback. It uses the same dialog files as tools/skirmish.py.

The earlier atlas encoding passed byte checks but produced unrelated characters in the list. Plain GBK displayed all four titles without clipping in native 800 × 600 cnc-ddraw screenshots on English 2.03, ACP 936. Use the configured renderer screenshot key in the disposable copy and keep captures local. The scaled desktop view obscured the error. This test does not identify the font or establish support on other code pages.

## Default save names

Run `py -3 -m tools.missions GAME --titles` to build local/mission-titles/MISSION.INI and MISSION1.INI. These private files contain original game text. The builder replaces only Name in map sections with GBK and verifies all 57 names. Preserve the separate titles of maps sharing a briefing. Use an unmodified disposable copy with no conflicting mission overrides.

The private preview reads 25 original and 14 Firestorm descriptions from the verified archives. It checks each map key, index and player range before matching the full English text at draw time. The generated MISSION.INI and MISSION1.INI end before MultiMaps. The source of the visible list entries is still unconfirmed. Keep the original English map names in player builds. Map titles are draft translations and the standard driver has no English map lookup table.

## Dialog glyph budget

### Private dialog page experiment

Run `py -3 -m tools.dialog_pages GAME` for offline checks. Append `--prepared PREPARED` with the same input as tools.root_preview to build a fresh disposable SUN. Run the runtime and native builds first. The ModDB EA 2.03 executable and archive are checked before page generation. No original lookup strings, generated tables or PCX files belong in Git. The normal driver does not define TS_DIALOG_PAGES.

The byte renderer at 0x59E2E0 skips values through 0x20 and maps the unsigned byte plus one to a cell. The caller at 0x59E100 takes the font stem and text before width measurement at 0x59E14E. The private driver redirects exact dlgsys labels at this boundary, using the original routine for measurement, wrapping and drawing. Its cache lookup at 0x5FE100 and lazy load at 0x5FDCC0 use the original pair of palette modes. Missing sheets fall back to the original text. No page overwrites another. Each page holds 125 codes from 129 to 254 excluding 160. The codes bypass CP936 conversion only inside this draw. Lists and other fonts retain their previous paths.

The stress check packs 772 distinct Han characters into seven pairs and verifies both masks and reserved cells. The live preview adds one pair for 40 labels including 106 new characters. At 1920×1080 borderless on ACP 936, use the standard patch for the [grouped checks](PLAYTEST.md). The private title experiment is on hold. Check dialog-page-init, dialog-page and dialog-missing in movie-upload.log. The selector uses the whole incoming string, so identical text in unrelated contexts could also match. Verify scoping, cache reloads, clipping and multiline wrapping before considering release.

### Standard profile

The ModDB EA 2.03 profile loads 527 labels plus two separate storm strings. The multiplayer file adds 199 control labels across 24 templates, eight colors and twelve terrain, time and size items. The terrain file adds 16 fixed labels to dialog 107. Four rule labels in dialog 199 and the timed confirmation in 217 share that page. Strings 10, 164, 293 and 328 cover confirmation and save feedback. The first 490 encodings and 144 default glyph assignments remain unchanged. The combo at 0x5F7843 inserts strings 856, 694, 696, 699, 857, 858, 695 and 859 into control 1290.

In the 1080p private preview the player nickname and terrain labels rendered correctly. Both states of the color combo interpreted every CP936 byte as an atlas slot, reproducing all eight incorrect strings. Keep CP936 at the DLL boundary. The mounted campaign driver switches 45 matching strings to zdc0000 and 30 additional fixed strings to zdc0001 before measurement. The delete prompt (165) is joined to the save name with a newline and uses the default atlas. System messages stay in CP936 for Windows. Run `py -3 -m tools.language_audit GAME PREPARED` with PREPARED pointing to the generated TS-Chinese/game folder. The private local/language-review.tsv groups unchanged resources and the 84 additions. Base dialog 101 reuses 12 Firestorm dialog 107 rows and dialog 110 reuses 16 through config/terrain-aliases.json. Check matching English captions with tools.dialog_pages. Both generators show dialog 232 control 1592. Dialogs 124 and 208 are selected by 0x57c590. The four Yes/No controls reuse strings 11 and 12. IDs 266 and 759 are setup errors. The modified-map warning and missing-preview notice use five distinct controls (915–919 at 0x69ad90 through 0x69ae24). Keep map titles unchanged and check the warning in a private lobby if encountered. The final column lists only adjacent constant loads and calls to 0x472350 in the verified EA executable. A blank cell cannot exclude indirect use. ID 2 appears alongside multiplayer results at 0x568da6, 168 supplies the disc name at 0x44e80a and 4–5 format prices at 0x5f4ebb and 0x5f4ee7. Keep their formatting intact. Dialog 247 uses DialogBoxParamA at 0x49557b. Its six fields use the Windows template directly. Preserve the historical website as text. Verify the template offline without triggering a crash. The installer check verifies IDs, values and placeholders. Test victory and defeat notices separately because some game screens bypass the DLL. Keep its tile set separate from dlgsys during patch assembly. TS_DIALOG_PAGES adds the separate zdf preview and logging only. The keyboard and campaign lists still use their original CP936 route.

In the EA 2.03 private preview at 1920×1080 borderless, all eight rows kept their colors and the closed field showed 天蓝色 after selection. Random map controls showed 冻原, 下午 and 小型 for both dimensions. All four times rendered correctly. Next inspect map selection dialogs 112 and 205, the 16 terrain labels on the standard page, expanded environment and size lists and the abort prompt. Keep runtime placeholders such as Msg and Button 3 unchanged. Check the widths of the rule labels and the confirmation prompt in game. English multiplayer map names are intentional. The table below describes earlier capacity experiments.

The general catalog has 158 verified resource entries. These translations have passed write/read checks only. The 22 labels in translations/skirmish.zh-CN.json are a separate experiment. Counts below use distinct Unicode characters including punctuation, before padding. Each row includes dialog 180 and only the listed additions.

| Additional dialogs | Labels including 180 | Slots required |
| --- | ---: | ---: |
| None | 22 | 62 |
| Campaign selection (148) | 27 | 64 |
| Pause (181) | 29 | 81 |
| Pause, abort, load, save and delete (181–183, 692, 693) | 51 | 90 |
| Previous group plus campaign selection (148) | 56 | 92 |
| Settings (126, 213, 214, 216, 245, 3003) | 74 | 110 |
| All groups above plus in-game audio (184) | 116 | 144 |

## Campaign text

Use [the terminology list](translations/terminology.zh-CN.json) across titles, paragraphs and DLL summaries. The wrapper protects longer matches first. Keep Cyborg Commando distinct from bio-toxin references.

Run `py -3 -m tools.missions GAME` to build local/missions.json for review. It joins the original map title, Chinese title, actual briefing reference and ordered English lines. Track Chinese titles in translations/mission-titles.zh-CN.json and translated paragraphs in translations/briefings.zh-CN.json. Keep the extracted English text local. Neither catalog is installed by the menu builder. Original single and double @ markers remain in the English lines. Chinese paragraphs are keyed by briefing reference, independent of physical line wrapping. The review index exposes them as zh_paragraphs. Base-game GDI covers 19 sections, 20 maps and 42 numbered objectives. GDI9B has two objectives with no @@ separator between them. GDI10B explicitly requires destroying the factory even though the shorter string 784 ends at recording its location.

### Briefing text path

Static observations for English 2.03 Game.exe with SHA-256 314b9a18de277064c3234493e309384b44691cc9be5a89fa68448af166852283 follow. Addresses refer to the mapped image at its preferred base.

- RestateMission uses SCORE.PCX at 0x5C04AF. At 0x5C0509 the text rectangle starts at (110, 60) relative to the 640x400 panel and spans 420x280. The measured block is centered, with lines sharing a left edge. The preview approximates this with ink widths, a 20 px pitch and 6 px paragraph gaps. All 56 proofs fit. Nod red approximates the captured screen. GDI green also approximates the captured screen.
- The font constructor call at 0x5C0AEF selects FULLFNT3.SHP and SIDEFNT3.PAL via 0x571E50. The width routine at 0x572400 handles spaces separately and uses the third frame of each printable triplet, starting at byte 33. The advance is the frame width plus one. Measurement at 0x572310 steps through bytes. Do not pass UTF-8 directly to this path.
- A candidate SHP in TIBSUN.MIX at byte 40076888 has a 20x20 canvas and 648 frames. Inspecting uncompressed frame 98 shows A and frame 197 shows b, consistent with the expected indexing. The three frames per character cannot cover the entire Chinese catalog simultaneously.

## Font provenance

Sidebar masks use the unmodified 10px Simplified Chinese monospaced BDF from the same Fusion Pixel release. Archive SHA-256 a6c58b0d23eb0e0dc011ab11c49974b9fccd069f22a89a49e889d205dbd4a2f3. The additional Boutique Bitmap notice is under fonts/fusion-pixel/LICENSES. The project supplies a separate original bitmap for U+72B8. Keep shortened icon labels in translations/cameos.zh-CN.json. They do not change the general catalog.

Briefing proofs use the unmodified Simplified Chinese 12px monospaced BDF from
[Fusion Pixel 2026.11.10](https://github.com/TakWolf/fusion-pixel-font/releases/tag/2026.11.10).
The release ZIP SHA-256 is bbf8efa39f165dee5e52ed1c2ccc21f7d7d32dd6e536190cba55065220b2c0a5.
Keep the bundled OFL and all upstream notices. The renderer checks the BDF
digest and reads the bitmap at native size with a 10 px ascent, no smoothing
and no system fallback. Run the full test suite to check visible ink for every
non-space character. This does not change the in-game font.

The unmodified SourceHanSansCN-Bold.otf version 2.005 comes from [Adobe](https://github.com/adobe-fonts/source-han-sans/tree/release/SubsetOTF/CN). Keep [SIL OFL 1.1](fonts/LICENSE.txt) alongside it when redistributing. The reserved font name is Source. The builder registers the face privately and checks the family and glyph coverage before drawing.

## Video

The scanner writes local/*-video.csv with WVQA header offsets, dimensions, frame counts, frame rates, estimated durations and SHA-256 hashes. Clips can repeat. Match identical hashes first and check different encodes visually before sharing timings. Offsets do not establish mission names.

Run `py -3 -m tools.subtitles GAME` to validate the original movie and export a UTF-8 SubRip file under local/subtitles. The native renderer build runs this step too. Use the same game copy for building and playing. Rebuild after changing movies or tracks. Keep game-derived video and audio out of source control.

Tracks use zero-based start frames and exclusive end frames. Each cue contains one or two lines. The generator compares SHA-256, frame count and frame rate, rejecting distinct indexed clips of the same length as a translated movie. Duplicate copies with identical hashes are allowed. Runtime matching uses total frame count alone. Modified installations and unindexed clips can therefore produce false matches.

The finale repeats McNeil’s line from the Vega dam briefing and Umagon’s greeting aboard the ship. Preserve both callbacks. The plural usage in the first meeting and tutorial entry 357 support translating “blunt” as 钝皮. Use 亮皮 for the reciprocal “shiner” in the first meeting and Hamburg briefing. Review the phonetic rendering 本塔西 at 00:21 in the dam scene before release.
