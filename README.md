# Tiberian Sun and Firestorm · Simplified Chinese localization

**EA has not endorsed and does not support this product.**

[简体中文](README.zh-CN.md) · [Download v1.0.0](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/releases/tag/v1.0.0) · [Release notes](releases/v1.0.0.md) · [Report an issue](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/issues)

This free patch adds Simplified Chinese to Command & Conquer: Tiberian Sun and its Firestorm expansion. Play all four campaigns from the original menus, jump to a mission or play a skirmish against the computer. English voices and original music are preserved. The game is not included.

## Start playing

1. Use the [EA English freeware 2.03 release with Firestorm on ModDB](https://www.moddb.com/games/cc-tiberian-sun/downloads/cc-tiberian-sun-with-firestorm-free-full-game). You need 64-bit Windows, .NET Framework 4.8 and system code page 936 (Simplified Chinese). Python is unnecessary.
2. Download **`TS-Chinese-v1.0.0.zip`** from the release page and extract everything into `SUN`. The three programs below should be in the same folder. You can skip the source archives.
3. Double-click **`TS-Chinese.exe`**. Allow time for the first launch to verify your installation and prepare Chinese resources locally.

| Program in SUN | Purpose |
| --- | --- |
| `TS-Chinese.exe` | Open the Chinese menus to start a campaign, load a save or play a skirmish |
| `TS-Missions.exe` | Choose a mission in the Chinese console selector |
| `Game.exe` | Start the original English game |

**Upgrading from an alpha** — Exit the game, move the entire old `TS-Chinese` folder outside `SUN` as a backup, then extract the new ZIP and replace the patch programs in the root folder. After the first successful Chinese launch, copy only the saves you need from the backup’s `game` folder into the new `TS-Chinese/game`. Keep the backup. Old saves retain their branch state.

[Installation, upgrades and removal](TS-Chinese.en.txt) · [Troubleshooting and feedback](PLAYTEST.md) · [Building from source](DEVELOPMENT.md#windows-patch-build) · [Guided developer tests](DEVELOPMENT.md#guided-playtest)

## What’s translated

| Area | Coverage |
| --- | --- |
| Menus and settings | Both main menus, game and scroll speed, graphics, volume, music, hotkey groups and descriptions, common save, load and confirmation prompts |
| Four campaigns | 57 mission map titles, 56 briefings, 126 objectives, base campaign region intelligence and mission results. Press Esc and choose 查看简报 to reread objectives |
| Movies | 1,177 Chinese cues across 37 base game and 20 Firestorm clips with original audio. See the [English and Chinese tracks](translations/subtitles/) |
| Battlefield | 246 map-triggered mission messages, ion storm and low power warnings. Hover over units, structures, minerals, unexplored terrain or the power bar for details |
| Sidebar | 264 unit and structure names, seven support powers and 59 overrides on 28 campaign maps. Icons use short labels, support tooltips use full names, and regular production keeps prices and queue numbers |
| Skirmish | Factions, colors, rules, random map settings, generation progress, sidebar and results. Map names remain in English |

## In-game screenshots

The 10-second campaign result comes from a developer test. The player patch preserves normal victory conditions.

| Nod skirmish sidebar and support powers | Skirmish results |
| --- | --- |
| ![Hunter Seeker, Multi-Missile, Chemical Missile and EMP icons](docs/screenshots/skirmish.png) | ![Losses, kills, economy, score and elapsed time](docs/screenshots/skirmish-score.png) |

| Movie subtitles and battlefield messages | Sidebar icons |
| --- | --- |
| <img src="docs/screenshots/subtitles.png" width="660" alt="Chinese captions below the movie"><br><img src="docs/screenshots/prompt.png" width="660" alt="Instructions for deploying the construction vehicle"> | <img src="docs/screenshots/sidebar.png" width="220" alt="Chinese unit and building names on both columns of icons"> |

| Firestorm campaign selection and difficulty | Keyboard categories, commands and help |
| --- | --- |
| ![Firestorm GDI and Nod campaigns with difficulty slider](docs/screenshots/campaign.png) | ![Bookmark 2 with Chinese help and its Ctrl+F10 binding](docs/screenshots/hotkeys.png) |

| Tiberian Sun, first GDI mission | Firestorm, first Nod mission |
| --- | --- |
| ![Green briefing with three objectives for restoring the base](docs/screenshots/gdi.png) | ![Red briefing with three objectives for recovering CABAL’s core](docs/screenshots/nod.png) |

| Two target regions for GDI mission 3 | GDI mission 1 results |
| --- | --- |
| ![Chinese intelligence below the map for the highlighted region](docs/screenshots/regions.png) | ![Chinese labels for efficiency, losses, funds and elapsed time](docs/screenshots/score.png) |

## Campaigns, display and controls

- **Story progression** — Start from the Chinese main menu. Hover over target regions to read intelligence in the base game. Firestorm skips the region screen after missions 1–8 as in the original.
- **Direct missions (experimental)** — Open `TS-Missions.exe`. Select a campaign and mission by number or enter a [mission ID](translations/mission-titles.zh-CN.json) such as `GDI3B`. Press Enter for normal difficulty and again to start. Use `0` to go back or `Q` to quit. Direct starts skip startup logos and retain mission movies. Some branches share movies. Aborting returns to the selector. From `SUN`, you can also run `TS-Chinese.exe --mission GDI3B --difficulty normal` with `easy`, `normal` or `hard`. Direct starts cannot reconstruct earlier branch flags and default to the first route for a shared map.
- **Resolution and saves** — Both languages share `SUN.INI` and `KEYBOARD.INI` in the root folder. Chinese saves live separately in `TS-Chinese/game`. We recommend 1920×1080 and `StretchMovies=no`. At 1280×960 or above, centered 640×400 full-screen movies double to 1280×800 with subtitles below. Lower resolutions retain the original size. Menus and small video calls stay at native size.
- **Right-button drag** — In the default mouse mode (`ScrollMethod=0`), scrolling follows elapsed time for a consistent feel at higher game speeds. Adjust scroll speed in game. To restore original behavior, set `RealTimeDrag=no` under `[Scrolling]` in `TS-Chinese/settings.ini` and restart. Edge scrolling is unchanged.

## Known limitations

- Only the English release above is supported. Keep the original files and all 18 standalone expansion maps. Other releases, modified executables and third-party mods are unverified. Some online screens, key names and unmatched labels remain in English. Some windows may move to the upper left at 800×600.
- Unexpected cross-map messages can display incorrect glyphs. Another 168 original prompts lack confirmed triggers and remain in English. Direct starts, progression from older saves and some support tooltips need more live testing.
- Movie transcriptions and timing are still under review. Five small video calls and exclusive fullscreen have limited testing. Installation movie subtitles are offline only. Direct3D 9 also provides experimental captions for 24 story voice events across seven maps. Their matches and timing need review. Routine EVA and CABAL alerts have no captions.

## Rights and reuse

This community mod is intended for free, noncommercial distribution under the [C&C modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq). Game assets and trademarks remain with their respective owners. Project licenses exclude the game artwork in screenshots and the original dialogue. Keep generated files in `local/` private.

See the [license overview](LICENSE) for the scope of each license.

- **Code and build tools** use [GPL-3.0-only](LICENSES/GPL-3.0-only.txt). When distributing binaries, follow the GPL’s corresponding source requirements.
- **Original contributions to translations, documentation, subtitles and artwork** use [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). Credit the project and contributors, indicate changes, use the material noncommercially and share adaptations alike.
- **Adobe Source Han Sans CN Bold** retains its [SIL Open Font License 1.1](fonts/LICENSE.txt).
- **Fusion Pixel 12px** is used in briefings and in-game text. See its [SIL Open Font License 1.1](fonts/fusion-pixel/OFL.txt) and [upstream notices](fonts/fusion-pixel/LICENSES).

Suggested credit for adapted text — [TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n) by Mikura Kyouka and contributors, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Describe your edits alongside the credit.
