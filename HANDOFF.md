# Developer handoff

Initialize third_party/cnc-ddraw with `git submodule update --init --recursive`. The ts-l10n fork provides optional Movie and Campaign callbacks. Full-screen movies now double when space permits. Keep menus and child windows unchanged.

Use the ModDB EA freeware SUN folder linked in README.md for all new work. The previous installation has unknown provenance. See [game baseline](DEVELOPMENT.md#game-baseline) for the EA playtest and remaining subtitle check.

Read AGENTS.md and check the current working tree before editing. Use DEVELOPMENT.md for procedures. Keep updates concise and in Chinese. Commit verified milestones locally.

## Current checkpoint

The maintainer confirmed menus, movies and battlefield entry at 1080p on the EA redirect preview. Next localization targets are the next-mission strategic map text, mission results (efficiency, best scores, losses, funds and time), speed and volume submenus. These remain deferred.

Use tools.release for the SUN-root ZIP with a windowless TS-Chinese.exe and separate English Game.exe. Verify Language.dll warnings 685 and 686 in FSGDI01. Use tools.playtest only for a private prepared folder. Keep the original English assets on the tester's machine. Check the first hosted run and the tag draft only after the maintainer pushes. Do not publish.

The clean local v0.1.0-alpha build passed 67 tests. First launch from a Chinese path with spaces created the copy using English 2.03 on ACP 936. At 1920×1080 borderless, GDI1A showed Chinese prompts and all three opening sidebar names. The second launch reused the copy and displayed opening subtitles. Firestorm and other machines need a separate packaged check.

Use [one guided playtest](DEVELOPMENT.md#guided-playtest) for non-developers. Keep experimental builds out of the participant route. Ask for an exported text report and selected screenshots only.

The x86 renderer resolves exact English unit names on all 57 maps offline. Keep SidebarCameoText and ToolTips unchanged. Render Chinese names on the icons themselves and preserve native price tooltips. GDI1A showed three single-line Chinese icon labels with native price and Ready status. Check the production column, scrolling and Firestorm next. The Firestorm menu appeared in the latest prompt test but campaign selection did not open. Retest unique objectives.

Offline checks cover 9,089 reveal steps across 57 briefings and synchronous source restoration for 1,177 captions at both pixel depths. See [native rendering notes](DEVELOPMENT.md#native-rendering-investigation). The [DirectDraw staging check](DEVELOPMENT.md#directdraw-staging-check) passed with cnc-ddraw 7.1 and an untouched source. The base opening movie used a 640x400 crop from a 1920x1080 surface. The cropped DirectDraw test passed all 46 cues. The [movie texture preview](DEVELOPMENT.md#movie-texture-preview) now runs without the companion. Its original-size pass logged all 46 GDI opening cue starts at the expected frames in English 2.03, borderless 1080p. The separate MovieBlit test is not the live renderer.

Use the [native campaign preview](DEVELOPMENT.md#native-campaign-briefing-preview) for integrated briefings and movie captions. Base GDI to Nod via the menu and the Firestorm GDI opener worked. Test natural transitions separately. The same preview now switches native battlefield fonts. GDI1A and NOD1A showed message 20 in one session. See [battlefield checks](DEVELOPMENT.md#native-battlefield-prompts) for scope and remaining tests.

The maintainer confirmed that localization may modify game memory and use Ares-style DLL injection. The read-only description below applies to the existing companion. Pause the separate briefing window experiment.

The English 2.03 archive check covers 57 paired tracks with 1,177 cues, including Benghazi and the 13 pairs from the earlier handoff. All 60 Python tests and 2,029 x86 mask comparisons passed. The offline review report has 64 flagged lines. The existing preview predates these additions.

Both installation copies share a single track. The prison, pursuit and tracker pauses were retimed from audio. Check the short overlapping voices near 22 seconds in SIZZLE1. The next integration task is automatic map selection in the companion. Check the current map reader and scenario package boundaries before editing. Keep each original installation intact.

Use short audio excerpts for individual uncertainties. Keep transcripts, long logs and temporary work under ignored local/. Check both stereo channels when voices overlap. Avoid replaying entire clips in the conversation. Inspect any local helpers before use because they can overwrite tracks.

```powershell
py -3 -m unittest -v
py -3 -m tools.dialogue_review
py -3 -m tools.subtitles ../SUN
py -3 -m tools.runtime ../SUN
native\build.cmd
py -3 -m tools.menu ../SUN
```

Inspect each result. The review tool writes local/dialogue/review.html and review.csv. The native check reads reference.bin relative to local/runtime. Use native/build.cmd to run it in the correct directory. Rebuild the companion and DLL together after changing tracks. Do not mix builds because cue IDs can shift.

## Last working game preview

From the repository root on this machine, start the existing copy with

```powershell
.\local\preview3\briefing.exe .\local\preview3\game
```

Choose the base game and start a new GDI campaign. The first spoken line starts around 17 seconds into the campaign movie. Ctrl+Shift+B toggles a separate briefing. The companion reads its own verified English 2.03 child and never writes game memory. Running Game.exe directly bypasses companion captions in the older preview only. Only the first GDI map has matching native resources in this copy. Stop before changing maps. Use a new name with tools.preview for a fresh copy.

The first two copies failed to display captions. In f9bb60b, early layer initialization, placement below the centered movie and the copied cnc-ddraw Game profile with nonexclusive=true worked at 1920×1080 on a 4K desktop. All 46 opening cues matched desktop samples in order with `--verify-captions`. Other movies and exclusive fullscreen remain unverified. Dialogs use thinner Fusion Pixel glyphs. The campaign selection screen sometimes shrinks into the upper left. Leave layout polish for final QA.

## Remaining work

Finish both campaigns and Firestorm subtitle coverage. Check short clips for late speech. Resolve ambiguous movie lengths before enabling affected tracks. Review the marked English lines, names and timings. Preserve the GDI finale callbacks and Nod slogans. Use 弥赛亚 for Messiah, 救世主 for savior, 猛犸 Mk.II, 赛博格 and 赛博格特种兵.

Automatic native map switching, battlefield and unit text integration, broad dialog coverage and release packaging remain incomplete. Offline proofs for 56 briefings, 57 isolated map packages and the unit catalog do not establish live coverage. Keep WIP status and both player READMEs synchronized. Check AGENTS.md for the remaining specific tests.
