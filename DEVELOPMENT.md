# Development and testing

## Intermission font pages

Run py -3 -m tools.intermission GAME on the ModDB EA 2.03 baseline. This read-only experiment builds pages in memory. It does not install translations or alter the packaged driver.

The base MAPSEL data contains two blank entries (GDI00 and NOD00) and 62 nonempty Description references to 38 Language.dll strings (768–804 and 854). Phoenix is 769. Firestorm uses 16 inline GDIBRIEF and NODBRIEF sections, 02–09 per side. Their text differs from mission briefings. Both configurations specify TextRect=92,322,332,78. Check wrapping, scrolling and reveal independently of glyph capacity, especially string 803.

The score screen reads strings 18, 20, 19, 21, 23, 263, 22 and 17 in that order at 0x5E37D7 through 0x5E4A31. Its small font at [ebp+0x0C] is constructed at 0x5E3505 using FULLFNT3.SHP. Leave BIGFONT and numeric fields alone. Score width and drawing at 0x5E6AA0 and 0x5E6B58 and MSFont at 0x572432 mask to eight bits and clamp byte minus 33 to 0..216. The original file contains 648 frames, so avoid the upper endpoint. Increasing the SHP frame count alone cannot address more characters.

The prototype appends three Fusion Pixel frames per unique glyph and swaps 72 bytes of frame metadata per active slot. It verifies all three colors, byte round trips and restoration of the original file prefix after every page. The 55 selector and score pages need 757 glyphs (116 of 118 slots at peak). Including 56 briefings needs 942 glyphs and 406944 additional pixel bytes (118 slots at peak). This expands the shared repertoire only. The existing live bank has a different layout.

### Score preview

After building the runtime and preparing a disposable player SUN, run `py -3 -m tools.score_preview GAME --prepared SUN --quick-win`. Only the new copy receives a loose GDI1A.MAP with a short elapsed-time condition on the original victory action. This affects both entries in that copy. Use TS-Chinese.exe, base GDI, first mission. Omit --quick-win for normal play. Without --prepared the command only checks the original executable, catalogs and generated glyphs.

Use --campaign-wins instead of --quick-win to test GDI1A, GDI2A, NOD1A, FSGDI01 and FSNOD01 together. The builder checks config/quick-win.json against the original events and actions before writing. It accepts only unchanged loose Firestorm maps in a fresh root preview. These overrides affect both languages. Never distribute this folder. For the base GDI branch test, finish both accelerated missions, then alternate the two targets (GDI04 and GDI05, strings 770 and 771) and return to the first before entering the next briefing. Look for changed glyphs or stale lines. Check the other three campaigns independently. On the 1080p EA 2.03 preview, the FSNOD01 log recorded all seven visible score calls and the FSNOD02 font banks, with no hover call between them. The maintainer saw the results followed directly by a movie. The original FSNOD01 sets SkipMapSelect=yes and NextScenario=FSNod02.map. Both Firestorm campaigns set SkipMapSelect=yes on missions 01–08. The 16 inline descriptions have offline coverage only. Preserve the original progression and use base GDI for live hover tests.

The separate score-driver build selects a private copy of the tagged small font only on the non-owning lookup returning to 0x5E6E10. The shared font and large numbers stay untouched. Match each resource by both ID and score caller. The private page remains valid for delayed drawing. No hooks are enabled in player builds. At 1080p on ModDB EA 2.03 the quick win reached the GDI results screen. A native screenshot showed seven translated labels with intact numbers and faction names. String 17 was not observed. Check Nod, Firestorm and normal progression separately.

The hover path at 0x5543F7 passes the description from [ebx+0x10] and MSFont from [esi+0xB4] to 0x56C6F0 before measurement. The same score preview now covers region descriptions. Its private build compares fingerprints of the English text after ignoring whitespace and @ separators. The loader wraps English in place at 0x553F0C. The 54 entries yield 53 distinct fingerprints because the two Firestorm finales share text. Unmatched descriptions keep their original text and font.

The selector compiles 754 unique glyphs into a shared pixel pool. Each region retains a separate MSFont view and SHP storage so delayed animation draws cannot see the next region's page. Use the original palette, native line feeds and the game's reveal and scroll code. Verify widths against the phase 2 frame width plus one pixel and eight pixels for spaces. The standalone score check now also rebuilds and verifies the hover data in a temporary folder.

On the EA 2.03 root preview at 1920x1080 with cnc-ddraw and ACP 936, the maintainer confirmed Chinese text for Phoenix (769). Native screenshots showed the first and last lines during progressive reveal. The log showed three selections and a transition to the GDI2A briefing bank. In the revised preview the maintainer confirmed multi-region selection after GDI2A. The trace alternated 770 and 771 five times each without a text or font miss, then loaded the GDI3B briefing bank. This confirms switching between pages of 33 glyphs each. Check long entry 803, base Nod colors and visible briefing text separately. Do not infer natural carryover from quick victory.

## In-process localization

The maintainer authorizes runtime memory changes and Ares-style DLL injection for Chinese localization. Keep original installations intact. Test in disposable copies and verify the target game build before applying changes. The existing companion reads its own verified child process. Its read-only behavior is specific to that implementation.

Prioritize the native briefing screen. Trace font loading, character widths and drawing across mission changes. Compare against the existing single-map previews for faction colors, text reveal and controls. In-process rendering and automatic font switching remain unverified.

### Native rendering investigation

English 2.03 static trace. RestateMission calls 0x572310 at 0x5C0553 with the font at [esi+0x468]. Constructor 0x571E50 installs table 0x6D4B14. Slot +4 measures a byte. Slot +0x0C walks a string, handles LF and calls the width slot at 0x572782. Slot +0x10 and the string routine both call 0x47C780. Trace which path advances the reveal before replacing measurement and drawing together.

The movie loop enters 0x66B960 at 0x564575. The optional callback at [esi+0x53C] runs at 0x66BB08 before the frame update at 0x66BB0D. Another path reads that field at 0x66BD4A. Verify final DirectDraw presentation separately and check cue timing at transitions.

The x86 build compares synthetic padded 640x400 buffers byte by byte for transparent briefings inside 420x280 and opaque subtitles at 16 and 32 bits. TextSurface expects prepacked ink. Check actual pixel masks, pitch, lock lifetime and background restoration before live use.

The animated path reads text at +0x1C and an inclusive position at +0x24. LF advances the loop index at 0x56CDEE. The phase calculation at 0x56CDB2 caps age at two. The glyph and width calls at 0x56CDD9 and 0x56CDE2 use font slots +0x10 and +4. The position increments at 0x56CE45. ts_briefing uses Chinese catalog positions including LF and returns phase indices 1 through 3. Supply three packed faction colors. Verify the live duration, final hold and skip behavior separately.

When enabled at 0x5641EE, callback 0x564050 copies from player +8 through the surface at 0x74C5D8 at 0x5640CD. A similar copy occurs at 0x564787. MovieCaptions temporarily draws into a supplied movie rectangle for a synchronous copy, then restores the source to protect delta frames. Use one instance per player without reentry. The 12 px bottom margin is provisional. Verify the actual copy is synchronous and that writable pixels remain valid across it before using this path. Otherwise composite on a separate staging surface.

### Native campaign briefing preview

After preparing the movie texture preview toolchain, run `py -3 -m tools.movie_preview GAME --briefings --name campaigns-zh`. Launch Game.exe directly. The optional cnc-ddraw surface unlock callback selects the current map in the verified English 2.03 process. It updates only the reserved 50,976 bytes of glyph pixels in the generated tagged FULLFNT3 resource in the MIX cache. The original 71,960 bytes include the updated extension frame descriptors. ASCII remains intact. A 57-entry directory maps scenario names to 56 banks of 118 three-phase tiles. The game handles measurement, drawing and timing. The same build includes the shared tutorial table and a separate tagged GRAD6FNT resource.

### Native battlefield prompts

tools/tutorial_live.py assigns shared message characters first so all maps using an ID agree on its bytes. The remaining 118-slot budget is filled per map. The 14,796-byte font prefix retains ASCII. Each bank stores 16,992 bytes of 12×12 pixels. Keep the 57-entry prompt directory independent of the 56 briefing banks. The selected prompt and briefing indices can differ.

All 262 map and message pairs matched the isolated fonts pixel for pixel across 45 maps. Twelve IDs are shared. The other 12 maps have empty banks. All 168 unassigned nonblank entries and both blank entries matched the English table. These are offline results. In English 2.03 with borderless cnc-ddraw at 1920×1080, GDI1A and NOD1A both showed Chinese message 20 after returning to the menu and changing campaigns. The log recorded prompt indices 0 and 20 and briefing indices 0 and 19. Check a map-specific prompt after a natural transition, especially Firestorm. The game may invoke a translated ID outside the inferred map set.

All 57 map records and pixel banks matched fresh isolated packages built with the previous builder and current translations. At borderless 1920×1080, GDI1A showed green text and all three objectives. Resume worked. Returning to the menu and starting NOD1A in the same process selected red text and both objectives. A second build with periodic cache checks showed FSGDI01 captions, briefing text, transmission ending and both objectives. Test natural progression, reloads, FSNOD03 and other FULLFNT3 consumers. Avoid inferring campaign carryover from a menu switch.

### Movie texture preview

Run the native build first. After building the driver, run the [DirectDraw staging check](#directdraw-staging-check) before launching the game. On Windows with ACP 936, Git, Visual Studio x86 C++ tools, MSBuild and a Windows SDK, run `git submodule update --init --recursive` and then `py -3 -m tools.movie_preview GAME`. Keep local/movie-driver reserved for generated files. The build extracts the indexed third_party/cnc-ddraw commit into that directory and links native/movie_upload.cpp using the Movie or Campaign MSBuild option. The source ZIP in the patch is the archive used to build the driver. Keep both MIT notices for cnc-ddraw and Detours.

The [fork branch](https://github.com/Mikura-Kyouka/cnc-ddraw/tree/ts-l10n) starts at upstream 7.1 (541b5de). For driver changes, work on ts-l10n inside the submodule, commit there and stage the gitlink in the parent before testing. Uncommitted driver edits and branch tips are ignored. Ensure the pinned commit is available on the fork before publishing the parent. Avoid submodule update --remote for reproducible builds.

Run the new Game.exe directly. English 2.03 identification gates clock reads. Inspect movie-upload.log in the game directory for render-thread observations. A texture pitch of 4096 at 1920×1080 is distinct from the 3840-byte game surface pitch. The upload receives a fresh primary copy, leaving decoder pixels untouched. Confirm visible text separately from cue logging. The earlier MovieBlit experiment remains a standalone test.

In the English 2.03 base menu opening movie at borderless 1920×1080, the original-size texture pass logged all 46 first uploads at the authored start frames. A second run showed doubled captions centered under the movie in the same game window. Only the opening lines were spot-checked at that size. The small-screen fallback and all 1,177 doubled masks have offline coverage. Recheck campaign transitions and Firestorm before expanding this preview.

### 1080p scale preview

After the runtime and native builds, run `py -3 -m tools.movie_preview GAME --briefings --scale-preview --name scale-1080` with the EA freeware folder. Launch Game.exe in the generated game folder. This private experiment forces 1920×1080 and disables StretchMovies in the copy. It requests continuous uploads with minfps=-2. Regular builds omit the comparison controls.

On a static main menu or during full-screen video, hold Shift for 960×600 or Ctrl for 1280×800. Release to return to 640×400 before clicking. Compare each size separately for menu text and movie motion. Nearest-neighbor sampling at 1.5× has uneven pixel widths. Captions keep the same size below the picture. The experiment samples black margins on the foreground 1080p texture. It cannot identify every scene, so avoid these keys during gameplay or dialogs. Check movie-upload.log for preview heights 400, 600 and 800. Input mapping and fixchilds remain unchanged.

The DirectDraw check verifies both scaled rectangles, margin rejection and caption placement on synthetic pixels. The maintainer tried both sizes at 1080p and chose to enlarge only movies.

### Ion storm warnings

The EA English Language.dll has the approaching and active ion storm warnings in string resources 685 and 686. The combined build reserves eleven shared GRAD6FNT slots for translations/weather.zh-CN.json before assigning tutorial slots. The initial font also carries these glyphs before any map is detected. Validate the CP936 bytes of the generated DLL against every map bank. Both resource strings passed offline readback. Check FSGDI01 after the opening movie for actual font choice and timing. Do not assume skirmish loads a campaign bank.

### Automatic movie scaling

In regular builds the verified player must report a centered 640×400 frame on a 16-bit texture of at least 1280×960. Double the movie before checking for dialogue. Keep 80 pixels below the image for captions. Check for movie-2x in movie-upload.log. No hotkeys or mouse adjustments are required. The DirectDraw test covers pixel replication, padded rows, caption placement and fallback for small screens, off-center frames and small video messages. Verify continuous playback, transitions and menu restoration in game. Keep StretchMovies disabled.

### Movie geometry in English 2.03

The companion logs surface dimensions and source and destination rectangles on changes in total frame count. The rectangle fields are x, y, width and height. The pitch accessor at 0x48B360 reads the descriptor pointer at +0x20 for the observed surface class. The 130-frame startup clip reported 16-bit RGB565 with 3,840 bytes per row. The base menu opening movie (2,716 frames) reported a 1920x1080 surface with two bytes per pixel, a 640x400 source at (0,0) and the same size at (640,340) on screen. StretchMovies was disabled with borderless cnc-ddraw 7.1. Loose startup movie substitutions in the test copy did not produce the expected playback. Use the opening movie menu for this check.

MovieBlit accepts a source rectangle and a movie-sized scratch surface. The separate DirectDraw test covers the observed crop at all 46 opening cue starts, the untouched margins and a clean copy. The adapter is not connected to Game.exe yet. Verify the actual decoder format during campaign playback and test stretched video separately.

### DirectDraw staging check

After native/build.cmd, create a fresh ignored directory under local/ and copy ddraw_check.exe and ts_l10n.dll from local/runtime plus the built local/movie-driver/bin/Release/ddraw.dll and config/playtest-ddraw.ini renamed to ddraw.ini. Run .\ddraw_check.exe inside that directory. Keep these files private. The test uses an invisible window, normal cooperative level and three system-memory offscreen surfaces. It does not launch Game.exe.

With cnc-ddraw 7.1.0.0 (541b5de), the requested 640x400 RGB565 surfaces returned pitch 1280. MovieBlit writes only to scratch, unlocks before copying and falls back to plain video for unsupported formats or missing scratch. All 1,177 cue starts matched the reference compositor, with byte-identical source pixels. Check actual movie dimensions, pixel format, clipping and destination scaling in game before connecting this adapter. The test uses generated pixels and does not prove the live game uses the same format.

## README screenshots

The six PNGs in docs/screenshots/ are lossless 640×400 crops of the maintainer’s in-game captures. They show the Firestorm campaign picker, native key bindings, GDI and Firestorm Nod briefings, GDI region switching and the quick-win results. The last two illustrate the private score preview. Keep both README galleries in sync and distinguish development features from player builds. The game artwork remains the property of its owners. Keep the original captures private. The release file list excludes the gallery.

## Repository layout

| Directory | Contents |
| --- | --- |
| [translations](translations/) | Simplified Chinese text and terminology. The general DLL catalog is [zh-CN.json](translations/zh-CN.json). |
| [config](config/) | Dialog and battlefield preview selections. Catalog filenames in the dialog profile are relative to translations/. |
| [tools](tools/) | Python build and inspection modules, shared paths and the local game manifest. |
| [native](native/) | Standalone x86 text renderer and pixel comparison program. |
| [tests](tests/) | Unit tests discovered from the repository root. |
| [fonts](fonts/) | Pinned font files and their upstream notices. |
| [LICENSES](LICENSES/) | License texts for project contributions. |
| `local/` | Ignored output, private extracts and disposable game copies. |

Run Python modules from the repository root with `py -3 -m tools.menu "C:\Games\SUN"` or the corresponding command below. See [Local checks](#local-checks) for the basic build sequence.

## Native renderer

From the repository root with Visual Studio C++ x86 tools installed, run

```powershell
py -3 -m tools.runtime "C:\Games\SUN"
native\build.cmd
```

The generator reads mission references from the two pinned archives. It stores shared Fusion Pixel glyphs and 852 labels plus one label per subtitle cue under local/runtime alongside the font notices. The x86 DLL renders into a caller-owned 8-bit opacity mask with a 20-pixel line pitch. The reference file is for the test program only. Keep generated artifacts private.

Pass an uppercase map stem and BRIEF, TITLE, MSG/157 or UNIT/SLAV to ts_render. A null buffer measures the full layout. The reveal limit counts characters including spaces, excluding line breaks. Unit resolution prefers mission overrides, then expansion overrides, then common names. An unknown map or missing entry returns false so the caller can retain the original text. The test executable compares every mask with Python and exercises switching in one process. The separate companion supplies the live map name.

### Combined preview and dialogue review

Run `py -3 -m tools.preview GAME --name preview2` after building the native companion from the current catalog. The command creates a new local copy using the source video settings, the GDI1A package, menu archive and local COM manifest. It excludes saves. Start the printed command from the repository root. Log lines beginning with Movie, Caption and Panel indicate decoder recognition, cue selection and a successful layer upload respectively. None proves final screen composition. The original 1920×1080 borderless preview had no visible captions according to the player. The replacement uses UpdateLayeredWindow instead of WM_PAINT. Both dialog sheets now use 12 px Fusion Pixel masks (4,784 active pixels across 95 characters, previously 8,659).

Track listening drafts in translations/subtitles/TRACK.en.json alongside TRACK.zh-CN.json. Each row contains the start frame, exclusive end frame, English transcription and an optional review note. Run `py -3 -m tools.dialogue_review` to validate alignment and rebuild the searchable HTML and CSV. Commit both tracks together. Keep generated reports, game audio and footage private.

### Caption composition checks

For an optional desktop check, append `--verify-captions` to the companion command. During each active cue it samples the caption rectangle once after several polling cycles. Only counts are printed. No screen pixels are saved. The default launch does not sample the desktop. A successful check has matched ink counts and zero nonblack background samples. Other overlays, color processing or focus changes may affect the result.

In the English 2.03 borderless GDI opening with 1920×1080 gameplay, StretchMovies=no and a 3840×2160 client, the 640×400 movie occupied the center. The earlier panel started at y=1884. Moving the panel to y=1492 and enabling nonexclusive mode alone still yielded 0/505 white points on the first cue. Priming a one-pixel layer when the game first gains focus restored the expected 505/505 points. All 46 GDI opening cues then matched their ink samples in sequence with zero nonblack background samples. Run check.exe from local/runtime so it can read reference.bin. The preview changes only the copied ddraw.ini Game profile’s existing nonexclusive=false setting. Other resolutions and exclusive mode need separate checks.

### Briefing companion

After building, run `local\runtime\briefing.exe "C:\Games\SUN"` against a disposable English 2.03 copy. The executable checks Game.exe size and SHA-256 before launch. It reads only its own game child's scenario and movie playback fields. The MISSION.INI lookup at 0x5DDD3F uses the pointer at 0x7E2438 and the name at offset 0x800. The companion accepts known campaign filenames and hides the panel on focus loss or map change.

Ctrl+Shift+B toggles a separate click-through panel while the game has focus. It does not pause the game or replace the original briefing. In windowed cnc-ddraw at 800×600 the companion reported GDI1A during the opening movie. Windows reported its panel visible after the shortcut. Game-only screenshots exclude this panel. Composition, map transitions and fullscreen remain unverified.

## Unit and building names

Run `py -3 -m tools.units "C:\Games\SUN"` to compare the four type lists in the pinned archives and write a private bilingual review index to `local/units.json`. List numbers can repeat. Use object IDs as keys. The two base catalogs agree on 237 IDs. The Firestorm layer adds 28 and changes two existing names. ABAN02 has a spelling change with the same Chinese rendering. CA0016 has a separate translation in the firestorm object. JEEP has no Name field in either catalog.

The missions object contains 59 different Name assignments across 28 maps relative to their base or Firestorm defaults. Apply translations/mission-units.zh-CN.json only for the matching map and object ID. For example, SLAV represents Hassan in NOD3A and a priest in FSGDI05. The scanner splits the pinned archives at each Digest section because overrides can precede Basic. Map IDs still rely on inferred catalog order. All 57 action lists matched the previous scan. These checks cover the catalog and GBK encoding only. Runtime precedence and rendering remain unverified.

## Single-map preview

For later missions, run `py -3 -m tools.scenario "C:\Games\SUN" NOD10A --pixel-latin --direct-start`. The separate ZIP under `local/scenarios-pixel-direct/` redirects the matching campaign's Scenario row. Without pixel fonts the directory is `local/scenarios-direct/`. Choose the normal campaign entry for that side. Use a disposable copy and stop after the selected mission. Prior campaign flags and carryover units may be missing.

In windowed English 2.03 with Firestorm and cnc-ddraw at 1920×1080, the base Nod selector launched NOD10A. Native captures showed message 157 and both briefing objectives. The target read GDI 升级中心 and 猛犸 Mk.II stayed on one line. Infiltration was not attempted. The Firestorm Nod selector launched FSNOD03 with messages 409–411 and all 14 briefing rows clear of the resume button. These captures used the legacy per-map packages.

In a window at 1920×1080, the FSNOD01 pixel preview showed aligned red CABAL, GDI and numeral glyphs, three objectives, message 251, 空位 and the default name Nod 01：重启行动 in one session. Save was cancelled. The separate battlefield font still places Latin letters high. Preserve the difference between the briefing's GDI base and message 251's Temple of Nod. Both match their English sources.

For a separate display check, the test copy used cnc-ddraw with fullscreen=true, windowed=true and maintas=true. The version selector grew from approximately 366 to 732 displayed pixels across when switching from a window to borderless fullscreen. It still spanned roughly one third of the screen at 1920×1080 internal resolution. This observation covers the selector only. Check the briefing separately in fullscreen.

Append `--pixel-latin` to the scenario command to write a separate ZIP under `local/scenarios-pixel/`. It replaces the three animation frames for each printable ASCII character used in the briefing except spaces and the @ separator. Character codes stay unchanged. Other screens sharing FULLFNT3 may inherit these shapes. Default builds preserve native ASCII frames.

All 56 sections passed offline frame and width checks. In English 2.03 with Firestorm and cnc-ddraw at 1920×1080, the GDI1A restatement occupied the central 640×400 pixels. GDI and Nod aligned with adjacent Chinese text using 6×12 Latin cells. Message 20 was readable against black. Check native captures before judging legibility in a scaled window.

Run `py -3 -m tools.scenario "C:\Games\SUN" GDI1A` on ACP 936. Replace GDI1A with the target map ID. Each private archive in `local/scenarios/` contains the dialog DLL, ecache99.mix, both campaign selectors and one mission INI with localized titles and one selected briefing. The 45 maps with text actions also include TUTORIAL.INI and ecache98.mix. Start each test from a fresh disposable copy so the other 12 maps cannot inherit stale messages. Keep the original DLL and restore it after testing. Never publish these archives.

All 57 packages passed offline comparison against the separate builds. In English 2.03 with Firestorm at 800×600 under cnc-ddraw, GDI1A displayed Chinese message 20, pause controls and three distinct green objectives in the progressive briefing. The combined save dialog still needs a check. The preview does not switch resources between missions.

## Battlefield messages

The single-map `--pixel-latin` option also assigns 6×12 Fusion Pixel letters, digits and periods to spare GRAD6FNT slots after the 12×12 Chinese glyphs. Only selected message bytes reference them. Native ASCII glyphs, spaces and asterisks remain intact. All 45 nonempty sets passed offline readback. FSNOD03 uses 117 of 118 slots in this mode.

In English 2.03 with Firestorm at 1920×1080 under borderless cnc-ddraw, FSNOD01 message 251 showed aligned Nod and CABAL with the original Options label still visible. During campaign selection the displayed menu shrank into the upper left while the native capture remained centered. Recheck scaling on a clean copy before attributing this to any particular component.

Run `py -3 -m tools.tutorial ../SUN --bank` to rebuild all isolated pairs. The private local/tutorial/index.json lists message IDs and glyph counts for 57 maps. The 12 entries with no detected display-text actions have empty lists and zero glyphs. Do not reuse another map's pair for them. The 45 nonempty sets cover 246 distinct IDs, with 109 glyphs at most (NOD3A). Each table was compared with the English original and only the selected IDs changed.

Firestorm accounts for 80 distinct IDs across 13 nonempty sets, with 105 glyphs in FSNOD03. Preserve the five separate power plant counts in messages 412–416. The catalog covers all 414 nonblank rows. ID 258 contains one space and ID 387 is empty. Keep both unchanged. The 168 drafts outside the action scan passed individual offline pixel font builds and readback. Their runtime use and automatic switching remain unverified. Preserve dialogue continuations across IDs, including 319–320 and 336–338.

All 19 base Nod maps passed separate offline builds covering 118 distinct IDs. NOD3A used 109 slots. Use 升级中心 for the infiltration targets in NOD10A and NOD12B. See the map evidence below. Keep the NOD4B countdown split across IDs 199–201. Message 105 uses the transport aircraft identified in the NOD8A briefing.

All 13 base GDI maps with identified display-text actions passed isolated builds for 54 distinct IDs. GDI6B used the most glyphs (77). Seven other GDI maps had no matching actions. This does not establish full in-game coverage. Check the paired train messages 223–226, the capture warning 247 and the 猛犸 Mk.II arrival notices 229–230 in game.

Use `py -3 -m tools.tutorial ../SUN --map GDI1A` to build one private pair in local/tutorial/GDI1A. The other opening IDs are NOD1A, FSGDI01 and FSNOD01. Use only one pair at a time. This mode does not switch resources during play. It rejects unknown maps, empty selections, missing translations and font overflow.

The three pinned MAPS archives contain 57 alternating Basic and Actions sections. The index pairs them with the mission catalog in order, inferred from the section names and campaign sequence. This is not a directory lookup. Titles can differ or repeat. Action 11 has a message ID in its third field within an eight-field record. The scan found 246 distinct IDs across 45 maps. It cannot prove reachability or detect messages outside those records.

The opening maps reference 25 distinct IDs. Offline builds for GDI1A, NOD1A, FSGDI01 and FSNOD01 used 56, 80, 70 and 55 glyphs respectively. The following observations apply to the separate shared preview.

Run `py -3 -m tools.tutorial ../SUN`. The supported expand01.mix table includes both campaigns. Preserve its 416 IDs, including the gaps at 269 and 270. The builder checks the drafts in translations/tutorial.zh-CN.json and activates only config/tutorial-preview.json. The 12 selected messages need 102 of 118 extended slots. Other rows stay in English. The private TUTORIAL.INI and ecache98.mix in local/tutorial must stay together. Never distribute these game-derived files. Use a disposable copy with neither file present and remove both after testing.

On English 2.03 with Firestorm, windowed cnc-ddraw at 800 × 600 and ACP 936, direct GBK produced garbled text. Loose font markers did not change the opening message. A six-font expand98.mix test failed initialization and was removed. The ecache98.mix marker for GRAD6FNT.FNT appeared in GDI1A. The preview uses a bitmap template from TIBSUN.MIX offset 26624 with native 12 px Fusion Pixel glyphs and preserves the other glyph records. This does not establish the original filename of the template.

With the campaign preview loaded, the same pair displayed GDI1A connection message 20 and FSNOD01 engineer objective 251 in Chinese. The builder verifies the serialized font pixels and decodes selected lines. Check contrast on light terrain, longer messages, other uses of extended characters and map-specific ID coverage. This static font cannot cover the whole translation.

## Campaign selector experiment

Run `py -3 -m tools.campaigns ../SUN` on ACP 936. Keep local/campaigns private. Test BATTLE.INI, BATTLEFS.INI, Language.dll and ecache99.mix together in a disposable copy. Restore the English DLL and remove the three overrides afterward. The builder changes Description values in the supported battle lists and checks their CP936 readback. It uses the same dialog files as tools/skirmish.py.

The earlier atlas encoding passed byte checks but produced unrelated characters in the list. Plain GBK displayed all four titles without clipping in native 800 × 600 cnc-ddraw screenshots on English 2.03, ACP 936. Use the configured renderer screenshot key in the disposable copy and keep captures local. The scaled desktop view obscured the error. This test does not identify the font or establish support on other code pages.

Both base campaigns entered their respective opening battlefields. Firestorm Nod opened Operation Reboot. Firestorm GDI previously opened the Kodiak mission with the old title encoding and has not been relaunched with the new one. The Firestorm Nod save dialog showed 空位 after switching string.166 to native text. Save was cancelled. Skirmish controls appeared in Chinese in the same session. The selector alone left the default mission name in English. SUN.INI showed no current mission during the earlier GDI test or after exit.

## Default save names

Run `py -3 -m tools.missions ../SUN --titles` to build local/mission-titles/MISSION.INI and MISSION1.INI. These private files contain original game text. The builder replaces only Name in map sections with GBK and verifies all 57 names. Preserve the separate titles of maps sharing a briefing. Use an unmodified disposable copy with no conflicting mission overrides.

With the campaign preview and both title files on English 2.03, windowed cnc-ddraw, ACP 936, native 800 × 600 captures showed 增援凤凰基地 for GDI1A and Nod 01：重启行动 for FSNOD01 in the save edit field. Both saves were cancelled. Save persistence, loading and other missions remain unverified. Battlefield messages remained English.

The --combined briefing build now includes titles in the same INI. Do not overwrite it with a title-only file. GDI1A and FSNOD01 combined builds matched all 57 title records and the corresponding isolated briefing data offline. Retest both together in game.

## Contributing

Read the [component licenses](LICENSE) before submitting changes. Submit only material you have the right to contribute under the applicable terms. Code, tests and build configuration use GPL-3.0-only. Documentation and original localization content use CC BY-NC-SA 4.0. Keep executable logic separate from translation data. Record the source, author, version, license and modifications for third-party additions.

Keep game-derived previews and extracted data in ignored `local/`. Review staged files for game assets and personal information. For a binary release of covered software, provide the corresponding source under GPLv3 and retain applicable notices. Check the [C&C modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq) separately for game-related distribution.

## Local checks

Use Windows and Python 3.10 or later. All scripts use the standard library. Run from the repository root with the path to an English installation.

```powershell
py -3 -m unittest -v
py -3 -m tools.menu "C:\Games\SUN"
py -3 -m tools.ts_l10n "C:\Games\SUN"
py -3 -m tools.video_index "C:\Games\SUN"
```

## Language resources

The builder accepts Language.dll with SHA-256 `ab40933f572103663900afb4a1d93ca31d8dcf05752a612ca2e6e4c0ebe660e6`. It writes US English resource slots (1033). Check the language, control order and source text before supporting another binary.

Look up keys in local/en.json and edit translations/zh-CN.json in UTF-8. Dialog keys encode dialog ID, zero-based control index and control ID, or use the title suffix. String keys use the string ID. The 1,434 extracted entries cover dialog and string resources only. Track mission text, unit names and terminology separately with faction and scenario context.

Rebuild after editing. The builder checks GBK encoding and common format specifiers, reads back local/Language.dll and restores the original strings in memory for a byte comparison against the source blocks. An unchanged source and a successful round trip do not guarantee correct display.

## In-game checks

1. Use a separate, working English copy with Firestorm. Record the English baseline, then replace only the copy's Language.dll with the generated file. Keep other settings fixed.
2. Inspect 开始战役, 遭遇战 and 查看简报 in normal, hover and pressed states. Check centering, clipping and glyphs. Check 任务完成 separately as a string-table example.
3. Dialog 226 has six owner-drawn buttons (BS_OWNERDRAW). If labels remain English, verify the loaded module and look for image-based labels. For corrupted text, check code page conversion, multibyte handling and glyph coverage before choosing a redistributable font.

## Windows 2.03 test findings

A stale 32-bit COM registration pointed at a missing Blowfish.dll from another game. The English copy reported missing or damaged DLLs despite matching DLL hashes. For this specific case, copy tools/Game.exe.manifest next to Game.exe in a disposable test copy with its own BLOWFISH.DLL. Preserve any existing manifest. If Windows cached a previous launch, refresh the timestamp of the test executable with the game closed.

```powershell
(Get-Item -LiteralPath .\local\playtest\Game.exe).LastWriteTime = Get-Date
```

The manifest declares the local COM class for this executable. No system registration or security setting was changed. Both English and localized runs reached the menu. The localized process loaded BLOWFISH.DLL, Language.dll and ddraw.dll from the copy.

With cnc-ddraw 7.1.0 windowed, 800 × 600 configured and ACP 936, selecting the base game showed the same English labels in both runs. The animated menu has separate LAN, Internet, Serial / Modem and Skirmish actions. Dialog 226 alone does not describe that layout.
## Image menus and dialog probe

The supported English GMENU.MIX has SHA-256 `52ffd2e6c92799576dbb78857885e75d45723c8fcf7de8001e72908a8750e728`. The builder reads the embedded NewMenu.INI and three background PCX files at offsets tied to this digest. Edit translations/menu.zh-CN.json to change labels. Windows GDI renders Source Han Sans CN Bold at triple size before downsampling. Each state uses the original origin and image dimensions, which can differ from its clickable rectangle. All 44 RGB files must round-trip before output. Keep local/menu private because the generated images include game artwork.

Loose PCX files changed the visible menus for both games. Base-game Skirmish, Back and Firestorm Exit responded. The transition briefly showed the original English Exit. Disabled states were checked by file round trip only.

For the independent skirmish probe, suffix candidate dialog labels with their numeric dialog IDs in a disposable DLL. ASCII B180 appeared for Bases, while Chinese characters next to the digits were garbled. Test dialog.180.32.1306 and dialog.180.33.1361 separately from menu images. Mission text remains unverified.

## Bitmap font investigation

Run `py -3 -m tools.inspect_fonts "C:\Games\SUN"` to write grayscale contact sheets under local/atlases. Each PGM has 16 columns indexed by byte, with illustrative brightness rather than the game palette. The tested English archive yielded six candidates at offsets 704, 11344, 26624, 41424, 51232 and 78496. The first has 219 slots and the others have 255. Header matches alone can be spurious, including an overlapping match at 78482 with zero height.

A loose-file probe targeting slot 64 in four candidate fonts left the @ marker visible in dialog 180. The mapping between these blocks, filenames and controls remains unconfirmed. Verify file selection before relying on replacement glyphs.

### Follow-up controls

Visual inspection of slots 63 through 66 in all six decoded blocks showed the expected question mark, at sign, A and B. In the disposable 2.03 copy, redirecting slot 64 to a different digit in each of six loose FNT files left the repeated @ labels visible in the skirmish dialog. This result does not identify a renderer or prove that the files were opened.

Editing the main archive in place in the test copy and two experimental expansion packages each produced an initialization error. The experiments did not isolate archive loading from font validity. Restore the English archive and DLL, remove experimental overrides and verify startup between experiments. A future test should establish a positive control for package loading before testing fonts.

## Menu package

The 44 generated PCX files are also packed into local/expand99.mix. Entries use uppercase filename CRCs sorted as signed 32-bit integers. The unsigned order left the selector in English. Test without loose PCX overrides. A package with only the highlighted Exit image under its normal name showed white text even away from the cursor. The complete package displayed Chinese in both games. Keep this locally generated archive out of source control.

A separate single-entry test using the unchanged font block at 41424 under 6POINT.FNT failed during initialization. The correct mapping is still unknown.

## Skirmish experiment

Run `py -3 -m tools.skirmish "C:\Games\SUN"` on ACP 936 with the original English files. In a disposable game copy only, back up Language.dll outside the copy and place both outputs from local/skirmish together beside Game.exe. Stop if ecache99.mix already exists. Do not combine with local/Language.dll. After testing remove the experimental archive and restore the original DLL.

A white Exit control confirmed ECACHE loading. Filling six FNT bitmaps with solid pixels changed version text but left skirmish controls intact. Dialog 180 uses a separate pair of indexed images. DLGSYSA.PCX uses the monochrome sheet, DLGSYSI.PCX the color sheet. The 640 × 160 sheets use 45 columns of 14 × 18 cells starting with a reserved cell. Swapping the sheets produced faint text.

The maintainer confirmed the 1080p settings revision no longer drops glyphs. The keyboard preview adds dialog 163 and the reset prompt in translations/keyboard.zh-CN.json. Keep control 1229 dynamic. Preserve %2d in team labels and %d in descriptions. Keep categories 27 through 30 in the 144-glyph atlas. Command names and the help heading use CP936.

In dialog 163, both resource builders replace static control 1227 with a nonselectable owner-drawn list. The mounted Chinese driver routes text updates to native rows of up to 28 bytes without splitting double-byte characters. A standalone dialog resource lacks this update path. The earlier overlay overlapped the dropdown and was discarded. The list adds a thin inner border.

On ModDB EA 2.03 at 1080p with cnc-ddraw and ACP 936, the root preview showed bookmark 2 help with Ctrl+F10 intact. The maintainer confirmed command selection and dropdown layering. Repeat with long team descriptions in the packaged layout. Check both games without assigning or resetting keys.

The dialog profile includes options dialogs 126, 184, 213, 214, 216, 245 and 3003 with speed and detail strings 151–159. The original 95 glyphs retain their assignments. The standard 103-slot set supports every pair including blank padding (160). The combined profile uses 144 glyphs in 246 labels, with native CP936 for string 166 and the keyboard command catalog. config/dialog-extra-slots.json pins 49 additional characters as runs keyed by first cell. The extra high bytes require specific GBK partners. The first EA 1080p preview skipped control bytes 1–31 despite valid PCX ink. The revised profile uses 19 punctuation cells, including a GBK trail byte, preserving letters and digits. Check punctuation in unlocalized controls and shortcuts. Verify the exact labels through Windows CP936. Never reuse this encoding for user input. The two weather strings bring the player plan to 248 labels. The builder reopens the generated DLL and archive, checks Windows byte conversion and compares the ink pixels in each occupied cell of both sheets against the rendered glyphs. This cannot validate on-screen layout or dynamic overrides. Windowed English 2.03 on ACP 936 with the menu archive and paired preview loaded a copied NOD1A save. Pause, abort, load, save and delete showed Chinese static controls. Save and delete were cancelled. Abort returned to the menu. String 24 translated the working resume button on the separate English briefing screen. See the campaign selector test above for the corrected string 166. Save names, game controls and briefing text remained English. See the combined Firestorm test below.

Both 2.03 games showed green Chinese skirmish labels with cnc-ddraw in windowed mode. Cancel returned to the menu. Small strokes remain hard to inspect at reduced scale. The map name and color values remained English. No match was started.

## Dialog glyph budget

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

The earlier 68-glyph build displayed the campaign selector title and controls in both games. Initially the slider still showed Easy. Adding string IDs 148–150 raised the count from 64 to 68. All three values changed to Chinese when moving the Firestorm slider. The base game was checked before adding these three strings. The four English campaign names come from Description fields in TIBSUN.MIX and expand01.mix and remain untranslated. Do not truncate translations to fit. Test a scalable renderer with text measurement and drawing using the same glyph advances before targeting all groups. Keep dynamic player input and save names out of the remapped label set.

## Campaign text

Use [the terminology list](translations/terminology.zh-CN.json) across titles, paragraphs and DLL summaries. The wrapper protects longer matches first. Keep Cyborg Commando distinct from bio-toxin references.

Run `py -3 -m tools.missions "C:\Games\SUN"` to build local/missions.json for review. It joins the original map title, Chinese title, actual briefing reference and ordered English lines. Track Chinese titles in translations/mission-titles.zh-CN.json and translated paragraphs in translations/briefings.zh-CN.json. Keep the extracted English text local. Neither catalog is installed by the menu builder. Original single and double @ markers remain in the English lines. Chinese paragraphs are keyed by briefing reference, independent of physical line wrapping. The review index exposes them as zh_paragraphs. Base-game GDI covers 19 sections, 20 maps and 42 numbered objectives. GDI9B has two objectives with no @@ separator between them. GDI10B explicitly requires destroying the factory even though the shorter string 784 ends at recording its location.

Base-game Nod covers 19 sections and 39 numbered objectives. NOD4A uses Object One for the first heading. NOD11A includes a second paragraph warning against detection. NOD10A calls the infiltration target a radar facility in the introduction and a communications center in the first objective. The pinned MAPS02 scenario containing messages 157 and 158 links three GAPLUG buildings via tag 0A096AE0 to trigger 0A0973A0 (Spy on Comm), which displays 158. The GARADR has no tag. In the scenario with messages 57 and 60, three GAPLUG tags link to the Center A/B/C flags via the destruction triggers. TIBSUN.MIX names GAPLUG the GDI Upgrade Center. These static links inform the translation. Successful infiltration still needs a playtest.

Firestorm adds 18 sections and 45 numbered objectives for a total of 56 sections and 126 objectives. Its headings use ordinal words before Objective. Keep the faction-specific transmission ending on its own line before the objectives. Do not infer boundaries from the number of @ signs. FSNOD01 has three before its last objective, while FSGDI08 has one.

The current text uses 873 distinct non-ASCII characters including punctuation. Ten individual sections exceed even the full 103-slot dialog budget. FSNOD03 uses 118. These are text counts, not evidence that briefing body text uses the dialog renderer. After building the mission index, run py -3 -m tools.briefing_preview "C:\Games\SUN". Keep local/briefings/*.png private. Each proof uses the original indexed PCX from the corresponding SIDECD archive. The PCX bytes match those in the respective E01SCD archive. The Nod backdrop visually matches the NOD1A restatement screen. This does not establish runtime archive precedence.

### Briefing text path

Static observations for English 2.03 Game.exe with SHA-256 314b9a18de277064c3234493e309384b44691cc9be5a89fa68448af166852283 follow. Addresses refer to the mapped image at its preferred base.

- RestateMission uses SCORE.PCX at 0x5C04AF. At 0x5C0509 the text rectangle starts at (110, 60) relative to the 640x400 panel and spans 420x280. The measured block is centered, with lines sharing a left edge. The preview approximates this with ink widths, a 20 px pitch and 6 px paragraph gaps. All 56 proofs fit. Nod red approximates the captured screen. GDI green also approximates the captured screen.
- The font constructor call at 0x5C0AEF selects FULLFNT3.SHP and SIDEFNT3.PAL via 0x571E50. The width routine at 0x572400 handles spaces separately and uses the third frame of each printable triplet, starting at byte 33. The advance is the frame width plus one. Measurement at 0x572310 steps through bytes. Do not pass UTF-8 directly to this path.
- A candidate SHP in TIBSUN.MIX at byte 40076888 has a 20x20 canvas and 648 frames. Inspecting uncompressed frame 98 shows A and frame 197 shows b, consistent with the expected indexing. The three frames per character cannot cover the entire Chinese catalog simultaneously.

### Shared briefing font experiment

Run py -3 -m tools.briefing_probe "C:\Games\SUN" GDI1A NOD1A. This builds local/briefing-probe/MISSION.INI and ecache99.mix for a disposable base-game copy only. Use the original English DLL and no dialog probe. Stop if either destination exists. Move both files out after testing. The INI contains campaign sections only. The font preserves ASCII but reuses extended byte slots and can corrupt other extended characters. Never distribute either file. The 240-character cap is a conservative test budget, not an established engine limit.

On windowed English 2.03 with cnc-ddraw and ACP 936, a control swapping all H and X frame headers in ecache99.mix changed Hassan to Xassan in Restate Briefing. A second run with 69 glyph triplets and a 104-byte NOD1A entry showed Chinese text and both objectives progressively on the original red-on-black Nod screen. The English resume button returned to gameplay. Both runs used a copied save and the main menu archive. A third run used 95 shared non-ASCII glyphs. Starting GDI1A and then loading the NOD1A save in the same process showed green and red Chinese briefings respectively. GDI and Nod retained their Latin letters. Both resume buttons worked. The GDI introduction wrapped unexpectedly. The later 28-column limit and whitespace fix passed offline checks only. Retest wrapping, automatic transitions and Firestorm separately.

The 39 base game map records and 18 Firestorm records reference 56 distinct briefing sections. GDI5C.MAP shares GDI5B with GDI5B.MAP. Do not infer a mission from its position in the list. Language.dll strings 768–804 contain short summaries and generic objectives, separate from full mission briefings. For instance, GDI1A describes construction objectives that are absent from the short generic string. Never feed these paragraphs into the fixed dialog atlas.

### Isolated briefing packages

Run `py -3 -m tools.briefing_probe "C:\Games\SUN" --bank` to build 56 independent test pairs under local/briefing-bank. The index maps all 57 map names to their sections, including the shared GDI5B section. The game does not read this index. Never combine the pairs or distribute their contents.

Each pair has a campaign INI and ecache99.mix. The builder checks the frame pixels, parses the INI again and allows at most 14 rows at 20 px with 20 px of horizontal padding. FSGDI08 reaches the 400 px text limit. NOD11A, FSNOD03 and FSNOD06 reach 14 rows. Numbered INI lines and compact paragraph gaps require in-game verification. All sections use extended slots only. FSGDI03 uses 112 and FSNOD03 uses all 118. The builder rejects overflow and checks that the ASCII frame headers and all original pixel data remain unchanged. Other extended characters may still be affected.

On windowed English Firestorm 2.03 with cnc-ddraw, ACP 936, the menu archive and the English DLL, the FSGDI01 pair loaded loose MISSION1.INI and ecache99.mix. Restate Briefing showed progressive green Chinese text, the transmission ending and both objectives clear of the native button. Resume Mission returned to gameplay. Other isolated pairs still need runtime checks. Automatic selection and restoration of shared glyphs remain unresolved.

### Combined dialog and briefing test

Run `py -3 -m tools.briefing_probe "C:\Games\SUN" --combined FSNOD01` on ACP 936. Use a briefing section ID. The builder reads back the two PCX sheets and the SHP from one archive and verifies dialog strings against the DLL. Use all three files from local/combined/FSNOD01 in a disposable copy only. Back up the English DLL outside the copy. Stop if the destination INI or ecache99.mix exists. After testing, remove the two added files and restore the English DLL.

On windowed English Firestorm 2.03 with cnc-ddraw, ACP 936 and the menu archive, FSNOD01 showed Chinese campaign controls, pause labels, red briefing text, the transmission ending and three objectives. The Chinese resume button returned to the battlefield. Save was cancelled and the Chinese abort prompt returned to the menu. That build lacked the later campaign and save list fixes. Battlefield messages remained English. Only one section is mapped per combined build.

### Offline map selection

Run `py -3 -m tools.briefing_bundle "C:\Games\SUN"` to build local/briefings.zip.
Keep this archive private. It contains game-derived SHP data and is not an
installable MIX. The stock game does not read it.

The maps.json member maps case-insensitive map filenames including .MAP to
briefing IDs. Each ID identifies a .shp font and a .txt binary byte stream
with @ row breaks. The byte stream is meaningful only with its paired font.
The builder reopens the archive and verifies text and glyphs for every map.
All pairs matched the standalone bank on English 2.03. Unknown maps return
no pair. The next runtime check is to identify the active map at briefing
entry and ensure the original font is restored on return to gameplay.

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

The Benghazi briefing has 40 draft cues through the final order at 15 fps. Check the opening exchange and the news report against the original audio. The 57-track build covers 1,177 cues and 2,029 x86 masks. The 795-frame installation montage occurs in both base archives with identical hashes. Its stereo channels carry different voices, including Seth on the right and a power warning on the left. The SRT is an offline draft. Installer playback is outside the verified game process. Local speech recognition supplied drafts. Selected passages were checked directly against the audio, including the two Firestorm GDI opening uplink failures and the Nod finale crowd responses. Verify the fading chant and the change to synthesized voices in game. Keep the shared virus report aligned in fs-gdi-core and fs-nod-core. The local audio places the map report near frame 982 in nod-tracker, the prison transmission near 1041 in nod-prison and the replay order near 504 in nod-pursuit. Check live synchronization during final QA. Recheck the interrupted broadcast and the radio order after Vega’s distress call.

The 32-track build passed English 2.03 archive checks and 1,380 x86 mask comparisons. The 13 additional tracks use local Whisper small.en drafts. Recheck uncertain readings against the audio. Five 140×110 messages (61, 81, 96, 116 and 131 frames) may use a separate playback path. Check clock detection and overlap with battlefield text. The 245-frame clip has a two-part detonation order around 10–14 seconds. Check that the companion follows this short clip in game.

The scanner writes local/*-video.csv with WVQA header offsets, dimensions, frame counts, frame rates, estimated durations and SHA-256 hashes. Clips can repeat. Match identical hashes first and check different encodes visually before sharing timings. Offsets do not establish mission names.

Run `py -3 -m tools.subtitles GAME` to validate the original movie and export a UTF-8 SubRip file under local/subtitles. The native renderer build runs this step too. Use the same game copy for building and playing. Rebuild after changing movies or tracks. Keep game-derived video and audio out of source control.

Tracks use zero-based start frames and exclusive end frames. Each cue contains one or two lines. The generator compares SHA-256, frame count and frame rate, rejecting distinct indexed clips of the same length as a translated movie. Duplicate copies with identical hashes are allowed. Runtime matching uses total frame count alone. Modified installations and unindexed clips can therefore produce false matches.

The English GDI intro is 2,716 frames at 15 fps. Its 46 Chinese cues were timed from the local audio. Review the base commander's radio call sign and name before release. At 0x5644D3 the player sets the active movie pointer at 0x806E1C and clears it at 0x5645B1. The player's first field points to the decoder. The companion samples its current frame and total at offsets 0x4F8 and 0x4FC while the game is foreground. A separate bottom panel uses centered white Fusion Pixel text on black. No movie files are modified. This is a development preview. Check final composition and exclusive fullscreen separately.

The windowed English 2.03 run at 800×600 under cnc-ddraw logged SUB/0 through SUB/45 exactly once in sequence. Windows reported the companion panel visible during dialogue. Game-only captures did not show the overlay. Cue 5 text and two-line centering were corrected after this run and verified offline. The native check covers cue boundaries and all generated masks.

The Nod opening (2,506 frames, 42 cues) and Kane’s return (2,444 frames, 45 cues) passed offline archive and x86 checks at 15 fps. Verify the news anchor’s name and battle day number before release. The change in crowd response follows the dialogue and tutorial entries 17 and 126.

The GDI11A Kodiak defense (1,753 frames, 26 cues) and Nod finale (2,118 frames, 20 cues) use 15 fps. The final Kodiak order matches the briefing objective. Review the whispered reference to mists at 00:58 before release. Preserve the reversed order of the two parts of the slogan in the Nod finale.

The GDI finale (2,630 frames, 33 cues) and Hammerfest briefing (2,301 frames, 32 cues) use 15 fps. Cue numbers in logs reflect sorted track order at build time. The original GDI opening test predates these two tracks. Use the same build’s cues.inc to interpret logs.

The finale repeats McNeil’s line from the Vega dam briefing and Umagon’s greeting aboard the ship. Preserve both callbacks. The plural usage in the first meeting and tutorial entry 357 support translating “blunt” as 钝皮. Use 亮皮 for the reciprocal “shiner” in the first meeting and Hamburg briefing. Review the phonetic rendering 本塔西 at 00:21 in the dam scene before release.

## Campaign unit tooltips

Run `py -3 -m tools.runtime ../SUN` and `native\build.cmd`. The private tooltips.inc derives from the English 2.03 rules and map overrides. Pass a map stem and TIP/ followed by the complete CP1252 name to ts_render. The builder applies mission names before indexing and rejects conflicting translations for identical names within a map. Unnamed entries have no key. Leave unmatched text unchanged.

The x86 surface test compared 12,977 map/name masks against direct unit IDs across 57 maps. The temporary hover experiment required disabling native icon names. Keep SidebarCameoText and ToolTips unchanged.

### Sidebar names

Only the campaign graphics build enables the sidebar label hook. The verified English 2.03 game thread installs it through the Detours code already linked by the pinned graphics build. The label routine at 0x5f66e0 takes a name, a point relative to the sidebar clipping rectangle, the rectangle and a width. Draw the Fusion Pixel mask on the sidebar surface before the game adds status indicators. Preserve the native path for disabled labels, unknown maps and names, or names that cannot fit one 60-pixel line. The price formatter and rules stay untouched. At 1920x1080 in the borderless Direct3D9 preview, GDI1A showed the power plant, refinery and barracks labels at the bottom of their icons with SidebarCameoText and ToolTips enabled. The power plant retained its price and Ready status. The other column and scrolling still need checks.
## Game baseline

Use the EA freeware English 2.03 SUN folder linked in [README.md](README.md). Game.exe SHA-256 is `bb26c4c7ad134a6f21f936f11f128816b2489a1917ecb0aa0e302ca31e1c86d5`. Keep the installer and in-process renderer pinned to this build. Older companion instructions and observations for the 314b9a18 build are historical. CnCNet uses a different executable and archive layout.

The EA copy has two movie archives and 18 loose Firestorm maps. Validate the ordered map set before copying it privately. All 57 parsed campaign maps matched the previous build and all 57 subtitled movies passed identity checks. Never package maps. Use tools.playtest or the patch launcher for new tests.

In a private EA copy with cnc-ddraw Direct3D9 borderless at 800×600, the Firestorm menu, FSNOD01 opening subtitles and objective 251 appeared in Chinese. The campaign selector appeared small at the top left. Check at 1080p, then test reloads and mission transitions. The initial subtitle timing ran early. All 34 fs-nod-council pairs were retimed against local audio after this run. Recheck the first two lines at frames 28 and 76 and the interruptions in game.

## Loader study

The [Syringe project](https://github.com/Ares-Developers/Syringe) separates starting a child from extension behavior. This is an architectural reference only. No code or binaries were imported. Preserve a fixed EA baseline, a separate English launch and explicit feature ownership. Do not scan for arbitrary plugins.

On the hash-verified ModDB EA 2.03 executable, MSVC dumpbin /imports lists DDRAW.dll with DirectDrawCreate. Language.dll is absent from ordinary imports. This does not establish when or how the game resolves language resources. See the [Windows DLL search order](https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order).

Run `py -3 -m tools.loader_probe` with VS x86 tools. The disposable console fixture uses marker DLLs and never opens a game window. Both working directories selected system DirectDraw and the host directory language marker by bare and dot-relative name. An absolute path selected the private marker even with the other module loaded. These are synthetic Windows observations only.

Static inspection of the verified EA image identified two calls to LoadLibraryA with the bare Language.dll name. Their runtime order remains unknown. After tools.release, run `py -3 -m tools.loader_probe --renderer`. The root fixture loaded both system and private DirectDraw with distinct factory addresses. Explicit loading alone leaves the original static import in place. A second root host with a system import explicitly used the private factory for 640×400 RGB565 offscreen surfaces. All 1,177 caption copies preserved their source. All 46 GDI opening crops and the clean frame matched at 1080p.

Run `py -3 -m tools.loader_probe --prepared SUN` only with a trusted disposable EA SUN copy already prepared by TS-Chinese.exe. This executes local DLLs in an isolated test folder. String 166 differed between language libraries and returned 空位 from the private one. Specifying an assembly directory with the external manifest under the patch folder failed to create the COM object. Manifest resource 2 in a separate root fixture resolved the root BLOWFISH.DLL and created the object without a second copy or system registration. The class mapping disappeared after deactivation. This resource carrier simulates a launcher. No original executable was modified or run.

For comparison only, --linked selected the expected driver, language marker and external manifest through two paths to one synthetic host. The private developer command `py -3 -m tools.linked_preview GAME ZIP` prepared a disposable EA copy twice with two internal hard links and five optional DLLs set aside. No gameplay check was performed. Never link to the installation. Writes through either name affect the same file. Exclude this approach from distribution.

Keep campaign selection optional and separate from localization. Reuse the existing map index and direct-start experiment for standalone missions only. Do not change campaign progression or infer carryover.

## Root executable preview

Developer experiment only. Build the campaign driver and native fixtures with tools.release. Run `py -3 -m tools.root_preview` for the synthetic routing check. The fixture needs /manifest:no to match the external application manifest used by the EA game. Then run `py -3 -m tools.root_preview --prepared SUN` with a trusted disposable SUN folder already prepared by the current player ZIP. The builder creates another isolated folder under local. Launch its printed TS-Chinese.exe only. The diagnostic launcher logs selected module paths in TS-Chinese/modules.log.

Windows side-by-side resolution uses Game.exe.manifest and TS-Chinese/TS-Chinese.manifest. The TS-Chinese working directory supplies localized archives and receives saves. Root mode routes shared reads and settings back to SUN. The EA freeware 2.03 root Game.exe reached a Tiberian Sun window with 1920×1080 configured, StretchMovies off and cnc-ddraw borderless D3D9 requested. The process module list confirmed private DDRAW.dll, ts_l10n.dll and Language.dll alongside root BLOWFISH.DLL. No second executable or hard link was required. Module selection alone does not establish visible translations or gameplay. Check menus, captions, battle entry, shared settings and private saves in game.

The first root playtest showed Chinese movie captions but English menus and garbled dialogs. The relative movie log appeared in SUN. Resetting the synthetic working directory to the executable directory reproduced a missing expand99.mix. In root mode only, a request to return to SUN now selects the private working directory. The second EA run wrote the movie log in TS-Chinese at 1920×1080. The fixture checks both absolute and relative resets, unrelated directories, ecache99.mix, expand99.mix and MISSION.INI. Keep this separate from visual confirmation.

The maintainer confirmed the main menu, submenus and battlefield prompts rendered correctly in the second EA root preview at 1920×1080. The log recorded GDI1A briefing and prompt selection. Save isolation and settings persistence remain unverified in game.

The dual-language experiment removes Language.dll from the assembly. Only the Chinese child with the expected working directory selects the private language library for the bare EA request. Direct starts keep root Language.dll. Both launches still load cnc-ddraw and ts_l10n.dll. The direct launch skips movie localization, scaling callbacks, campaign glyph changes and sidebar translation. It does not restore system DirectDraw. Never swap manifests around process startup.

The synthetic check launches English, Chinese and English again. It checks the selected library path, shared settings readback and distinct same-name saves. On EA 2.03 at 1080p, the direct process loaded root Language.dll and the Chinese process loaded TS-Chinese/Language.dll. Both used the private driver. The root SUN.INI contained updated volume values without a second SUN.INI in the patch folder.

The maintainer confirmed both entry languages and settings persistence after restart. For a manual comparison, use a fresh prepared preview and start Game.exe first, then TS-Chinese.exe, closing each before the next. Compare both menus, dialog fonts and subtitles. Change volume and check it on restart. Check save isolation with disposable saves only. Keep the previous player layout until verified.

## Windows patch build

The Windows Actions workflow runs tests on pushes, pull requests and manual runs. Pushes and manual runs upload the ZIP and SHA-256. Only a pushed v-prefixed tag requests a draft release. Inspect the artifact and test an extracted copy before publishing manually. The workflow needs read access for builds and contents write access only for the draft job.

To reproduce on Windows, use a clean checkout with the [graphics prerequisites](#movie-texture-preview), the VS x86 tools, .NET Framework compiler and Python 3.13.12. Initialize the pinned driver with `git submodule update --init --recursive`. Run:

```powershell
py -3 -m unittest -v
py -3 -m tools.dialogue_review
py -3 -m tools.release redirect-preview
py -3 -m tools.verify_patch GAME local/dist/TS-Chinese-redirect-preview.zip
```

Run the last command privately on ACP 936 with the ModDB baseline. It prepares a disposable copy twice with an empty PATH and compares localized outputs with the developer builders. Keep game data out of CI.

Stage all build inputs before packaging. The workflow builds x86 binaries and compiles project text, glyphs, menu masks, briefing and tutorial banks into patch.dat without game files. config/campaign-prompts.json stores map selectors and action IDs. Check them against the game after map changes. Publish the matching -source.zip with the player ZIP and both checksums. The source bundle includes the indexed driver archive as cnc-source.zip.

On first launch the x86 .NET helper verifies the EA files, combines the precompiled changes with local images, tables and Language.dll, then installs a small private runtime in TS-Chinese/game. Only this child receives TS_CHINESE_REDIRECT. The campaign driver routes selected game reads to SUN and merges wildcard searches. SUN.INI and KEYBOARD.INI are shared. Saves and localized overrides stay private. Always start through TS-Chinese.exe. A clean upgrade requires moving the previous TS-Chinese directory aside.

The maintainer confirmed menus, movies and battlefield entry at 1920×1080 on the EA preview. The synthetic routing probe checks settings writes, resource enumeration and save isolation. Verify settings and saves separately in game.

## Guided playtest

Prepare the [graphics prerequisites](#movie-texture-preview) and use Windows with ACP 936, the .NET Framework 4 compiler and a working English 2.03 installation including Firestorm. From the repository root run:

```powershell
py -3 -m tools.runtime "GAME"
native\build.cmd
py -3 -m tools.playtest "GAME" --name ts-zh-demo
```

Use a fresh name for each build. The launcher embeds [Chinese](PLAYTEST.zh-CN.md) and [English](PLAYTEST.md) guides with seven corresponding sections. Preserve the numbering when editing. Only the generated Playtest.exe is needed as an entry point. Keep the game subfolder intact and private. The build removes redundant copies of the older companion from its new output. Do not distribute the folder as a patch.

Run `local\ts-zh-demo\Playtest.exe --check` for a file check and an in-memory report test across language switches. The GUI launched the campaign preview at 1920×1080 and re-enabled launch after game exit. Feedback is session-only until manually exported. The launcher does not collect logs or send reports. Test the save dialog and other display scales separately.
