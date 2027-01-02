# Simplified Chinese localization for Tiberian Sun and Firestorm · WIP

**EA has not endorsed and does not support this product.**

[简体中文](README.zh-CN.md) · [Developer guide](DEVELOPMENT.md)

This unofficial Simplified Chinese playtest patch covers menus, campaign briefings, battlefield messages and movie subtitles in Tiberian Sun and Firestorm. Translation review is ongoing. The game is not included.

## Install and launch

1. Use the [English EA freeware 2.03 release with Firestorm on ModDB](https://www.moddb.com/games/cc-tiberian-sun/downloads/cc-tiberian-sun-with-firestorm-free-full-game). Keep the original files and all 18 loose Firestorm maps in `SUN`. Other versions of `Game.exe` may be incompatible.
2. Download the player ZIP from [Releases](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/releases). Extract everything into `SUN` so that `TS-Chinese.exe` sits beside `Game.exe`. You can skip `-source.zip`.
3. From `SUN`, launch **TS-Chinese.exe** for Chinese or **Game.exe** for English. The first Chinese launch checks the game and prepares resources.

Requires 64-bit Windows, .NET Framework 4.8 and system code page 936 (Simplified Chinese). No Python installation is needed. Allow about 13 MiB after setup plus space for saves.

**Settings and saves** — Both languages share `SUN.INI` (including resolution) and `KEYBOARD.INI` in the root folder. Chinese saves stay in `TS-Chinese/game`. Before updating, exit the game and move the entire `TS-Chinese` folder outside `SUN` for backup. Private v0.2 settings do not migrate automatically.

Right-button scrolling uses elapsed time by default with the standard mouse mode (ScrollMethod=0). Adjust the speed in game. To restore the original behavior, set RealTimeDrag=no under [Scrolling] in TS-Chinese/settings.ini and restart. Edge scrolling is unchanged.

[Install and uninstall](TS-Chinese.en.txt) · [Playtest and feedback](PLAYTEST.md) · [Development and builds](DEVELOPMENT.md#windows-patch-build) · [Guided developer test](DEVELOPMENT.md#guided-playtest)

**Experimental mission selection**  In a disposable copy, open **TS-Missions.exe**. Choose a campaign and a mission by number, or type a mission ID directly. Press Enter for normal difficulty and Enter again to launch. Type 0 to go back or Q to quit. Selected missions should skip the logo and title and play the selected mission’s story video. Some branches share a video. Confirming an abort should exit the game and return to the list.

Alternatively, from SUN run `TS-Chinese.exe --mission GDI3B --difficulty normal`. Use a [mission ID](translations/mission-titles.zh-CN.json) with or without .MAP. Choose easy, normal (default) or hard. The request applies to one launch. Direct starts do not reconstruct earlier mission flags. Repeated maps use the first listed route. Existing saves retain their original progress. A normal double-click keeps the original menu.

## In-game screenshots

Click a playtest capture to view the full image. The accompanying `-source.zip` omits the gallery.

| Movie subtitles and battlefield messages | Sidebar icons |
| --- | --- |
| <img src="docs/screenshots/subtitles.png" width="660" alt="Chinese captions below the movie"><br><img src="docs/screenshots/prompt.png" width="660" alt="Instructions for deploying the construction vehicle"> | <img src="docs/screenshots/sidebar.png" width="220" alt="Chinese unit and building names on both columns of icons"> |

| Firestorm campaign selection and difficulty | Keyboard categories, commands and help |
| --- | --- |
| ![Firestorm GDI and Nod campaigns with difficulty slider](docs/screenshots/campaign.png) | ![Bookmark 2 with Chinese help and its Ctrl+F10 binding](docs/screenshots/hotkeys.png) |

| Tiberian Sun, first GDI mission | Firestorm, first Nod mission |
| --- | --- |
| ![Green briefing with three objectives for restoring the base](docs/screenshots/gdi.png) | ![Red briefing with three objectives for recovering CABAL’s core](docs/screenshots/nod.png) |

During a mission, press Esc and choose 查看简报 to review the objectives. The game retains the original faction colors, progressive text reveal and buttons.

### New in v0.4.0-alpha · Region intelligence and mission results

| Two target regions for GDI mission 3 | GDI mission 1 results |
| --- | --- |
| ![Chinese intelligence below the map for the highlighted region](docs/screenshots/regions.png) | ![Chinese labels for efficiency, losses, funds and elapsed time](docs/screenshots/score.png) |

Hover over a target in the base campaign to read its description. GDI region switching and results passed in a development copy. Long Nod descriptions still need review. Both Firestorm campaigns skip this map after missions 1–8 by design. The ten-second result comes from a developer test that triggered an early victory. The player patch preserves the original victory conditions.

## Coverage and known issues

- **Menus and settings** — Both main menus, game and scroll speeds, detail, volume, music and keyboard help have Chinese labels. The skirmish color list and random map terrain, environment, time and size options use a separate Chinese font page. Network rule labels and the display mode confirmation prompt are also translated. Key names, map names, some network settings and confirmation messages may remain in English. “Exit” may briefly appear in English during transitions. Some punctuation and extended characters may render incorrectly. The keyboard help box has a thin inner border.
- **Campaigns and saves** — Drafts cover 57 map titles, 56 briefings and 126 objectives. Chinese briefings were checked in all four opening missions. Default save names received spot checks. Full save, reload and campaign progression tests remain open.
- **Battlefield messages** — All 414 nonblank messages have drafts. Map triggers identify 246 of them. Messages triggered on unexpected maps may display incorrect characters. Ion storm warnings have separate translations.
- **Battlefield speech captions (experimental)** — Another 29 drafts supply captions for 24 voice lines across seven maps. They appear near the bottom of the battlefield in Direct3D 9. Matches rely on scripts and speech descriptions. Listening and live timing checks are pending. The remaining 139 drafts are inactive.
- **Sidebar icons** — Drafts cover 264 unit and building names, seven support powers and 59 overrides across 28 maps. With icon text enabled, names appear on the icons and hovering still shows prices. Unmatched names and those that do not fit stay in English.
- **Production and special weapons** — Five Chinese status labels await in-game checks, including Ready and On Hold. Queue counts retain their original formatting.
- **Movie subtitles** — 1,177 draft cues cover 37 base-game clips and 20 Firestorm clips. Both GDI openings received spot checks. The Firestorm Nod council scene has revised timing. Five small video messages and exclusive fullscreen still need testing. The installation montage has offline subtitles only. The [paired English listening drafts and Chinese subtitles](translations/subtitles/) may contain transcription errors.

We recommend **1920×1080** with `StretchMovies` disabled. At 1280×960 or above, centered 640×400 full-screen movies double to 1280×800 with captions below. Lower resolutions retain the original movie size. Menus and small video messages stay at their original size. At 800×600 the campaign picker may appear small at the top left.

When reporting issues, include the game version, faction, mission and where the problem appeared. For subtitles, include the approximate time and what you heard. Omit personal paths. Share only the original player ZIP and keep game folders, footage and saves private.

## Rights and reuse

This community mod is intended for free, noncommercial distribution under the [C&C modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq). Game assets and trademarks remain with their respective owners. Project licenses exclude the game artwork in screenshots and the original dialogue. Keep generated files in `local/` private.

See the [license overview](LICENSE) for the scope of each license.

- **Code and build tools** use [GPL-3.0-only](LICENSES/GPL-3.0-only.txt). When distributing binaries, follow the GPL’s corresponding source requirements.
- **Original contributions to translations, documentation, subtitles and artwork** use [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). Credit the project and contributors, indicate changes, use the material noncommercially and share adaptations alike.
- **Adobe Source Han Sans CN Bold** retains its [SIL Open Font License 1.1](fonts/LICENSE.txt).
- **Fusion Pixel 12px** is used in briefing previews and in-game experiments. See its [SIL Open Font License 1.1](fonts/fusion-pixel/OFL.txt) and [upstream notices](fonts/fusion-pixel/LICENSES).

Suggested credit for adapted text — [TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n) by Mikura Kyouka and contributors, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Describe your edits alongside the credit.
