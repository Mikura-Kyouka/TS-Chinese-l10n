# Simplified Chinese localization for Tiberian Sun and Firestorm · WIP

**EA has not endorsed and does not support this product.**

[简体中文](README.zh-CN.md) · [Developer guide](DEVELOPMENT.md)

This unofficial project is a work in progress. The local playtest requires your own working English 2.03 game with Firestorm. There is no installer or complete patch.

## Playtest patch

Use the [English EA freeware 2.03 release with Firestorm on ModDB](https://www.moddb.com/games/cc-tiberian-sun/downloads/cc-tiberian-sun-with-firestorm-free-full-game). Extract the entire patch ZIP into `SUN`. Keep the original files and 18 loose Firestorm maps. Start **TS-Chinese.exe** for Chinese or **Game.exe** for English. First launch validates the game and prepares Chinese resources. Always launch from SUN. Both languages share SUN.INI (including resolution) and KEYBOARD.INI in SUN. Chinese saves stay in TS-Chinese/game.

Requires 64-bit Windows, .NET Framework 4.8 and system code page 936. No Python required. Allow about 12 MiB after setup plus space for saves. Before updating, exit and move the whole TS-Chinese folder outside SUN for backup. Private v0.2 settings are not migrated automatically. Share only the original player ZIP. Players can skip -source.zip. See the [quick start](TS-Chinese.en.txt) and [playtest guide](PLAYTEST.md). The [guided test tool](DEVELOPMENT.md#guided-playtest) is for development only.

This build translates the ion storm warnings and retimes the Firestorm Nod council subtitles. At 800×600 the campaign selector may appear small at the top left.

With StretchMovies off and a game resolution of at least 1280×960, centered 640×400 full-screen movies automatically double to 1280×800 with captions below. Smaller screens keep the original movie size. Menus and small video messages stay at their original size.

## What works today

| Area | Status |
| --- | --- |
| Main menus | Tested in both games on English 2.03. “Exit” may briefly appear in English during transitions. |
| Settings | Added labels for game and scroll speeds, visual detail, volume, music playback and display options. The keyboard menu shows Chinese categories, command names and descriptions. The game displays help in a native list with a thin border. Key names and network controls may still show English. Some punctuation in bitmap controls may appear as Chinese characters. |
| Dialogs | A separate experiment displayed Chinese campaign selection and skirmish controls in both games. Difficulty values were tested in Firestorm. Pause, load, save, delete and abort controls were inspected in a base-game Nod mission. No saves were written or deleted. |
| Campaign text | Drafts cover 57 map titles, 56 briefings and 126 objectives. A separate experiment showed Chinese briefings with progressive reveal in all four opening missions across the two games. The first Firestorm Nod mission also showed the Chinese pause menu and a working Chinese resume button in the same test. It preserves ASCII but can affect other extended characters. The menu preview excludes this experiment. |
| Battlefield messages | All 414 nonblank messages have draft translations. The map previews use the 246 identified in campaign triggers. Separate builds passed offline checks for 45 maps. In-game checks covered the opening GDI connection message, the first objective in Nod mission 10 and the first Firestorm Nod objective. A single-map test also showed Chinese pause controls and all three briefing objectives alongside the GDI opening message in the same session. The campaign preview switches prompt fonts by map. The connection message appeared in both base campaigns after switching through the menu. |
| Unit and building names | Drafts cover 264 named entries and 59 mission-specific names across 28 maps. With sidebar labels enabled, the campaign preview draws Chinese names on the icons and preserves price tooltips. Three building icons were checked in the first GDI mission. Unmatched or oversized labels keep their original text. |
| Video subtitles | 1,177 draft Chinese cues cover 37 base-game clips and 20 Firestorm clips. The installation montage has an offline subtitle file only. Five in-game video messages still need playback checks. [English listening drafts](translations/subtitles/) accompany the Chinese cues for review. They may contain errors. The project licenses do not cover the underlying game dialogue. In-game spot checks covered the GDI opening in both the base game and Firestorm. An experimental Windows companion follows the game's playback frame. The menu preview does not include subtitles. The GDI opening displayed captions in borderless fullscreen. Exclusive fullscreen remains unverified. |

The dialog experiment requires Windows code page 936 and can garble other text. All four campaign titles displayed in Chinese during testing. The default save name appeared in Chinese in the first GDI mission of the base game and the first Nod mission of Firestorm. Saving and reloading were not tested. Skirmish map names and color values remain in English. The menu preview does not install the experimental DLL, dialog fonts or campaign text.

## Campaign briefing preview

With the [graphics build prerequisites](DEVELOPMENT.md#movie-texture-preview), run `py -3 -m tools.movie_preview "C:\Games\SUN" --briefings --name campaigns-zh`. Launch `local\campaigns-zh\game\Game.exe` directly. Press Esc during a mission and choose 查看简报 to read the briefing. This private build includes movie captions. It translates 246 battlefield messages identified in map actions. The remaining 168 nonblank messages retain their English text. Messages triggered outside the expected maps may display incorrect characters.

All 57 maps share one package. The game draws each briefing using its original background, font animation and controls. In the base game, returning to the menu and switching from GDI to Nod worked. The Firestorm GDI opening also showed Chinese captions and briefing text. Progression after victory and loading saves still need testing. Keep the original installation untouched.

## In-game movie subtitles

After the [graphics build prerequisites](DEVELOPMENT.md#movie-texture-preview), run `py -3 -m tools.movie_preview "C:\Games\SUN"`. Start `local\movie-native\game\Game.exe` directly and choose the base game's opening movie. Skip the companion. The first line appears about 17 seconds in. Use `--name movie2` for another copy.

This private test uses Direct3D 9 with 640×400 movies and StretchMovies disabled. On a 1920×1080 game screen, larger captions appear below the movie. Smaller screens can show captions inside the picture. Stretched movies and short video messages are unverified. Only GDI mission 1 has matching map resources. Exit before switching maps. Keep the original installation untouched.

## Experimental GDI opening

After the [native build](DEVELOPMENT.md), run `py -3 -m tools.preview "C:\Games\SUN"` on Windows with code page 936 and a clean English 2.03 installation with Firestorm and cnc-ddraw. Run the printed command in PowerShell and start the base GDI campaign. Use a new folder name with `--name preview2` for another build. Each copy needs space for the game archives.

Only the first map has matching native text. Stop before changing maps. The companion shows available captions automatically and Ctrl+Shift+B toggles a separate briefing. The first GDI line starts about 17 seconds into the movie. Use a fresh build for the borderless caption fix. The preview enables nonexclusive mode in the copy’s existing cnc-ddraw Game profile when available. Keep the generated copy private.

## Try the menu preview

1. On Windows, make a separate copy of the game and check that it starts. Close the game. Keep the original installation untouched.
2. With Python 3.10 or later, open PowerShell in the repository root. Replace the example path with the folder containing the copy’s `Game.exe` and run the following command.

   ```powershell
   py -3 -m tools.menu "C:\Games\SUN"
   ```

3. If the build succeeds, copy **only** `local/expand99.mix` beside the copy’s `Game.exe`. If that file already exists, stop. Keep `Language.dll` and `GMENU.MIX` unchanged.
4. Start the copy and select either game. To undo the preview, close the game and remove only the `expand99.mix` you added.

The builder checks for the supported English menu archive and loads the bundled font privately. No font installation is needed. If the archive is unsupported, report your game edition and the error message. Please leave out personal paths, game files, saves and generated archives.

## Rights and reuse

This community mod is intended for free, noncommercial distribution under the [C&C modding guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq). Game assets and trademarks remain with their respective owners. Keep generated files in `local/` private.

See the [license overview](LICENSE) for the scope of each license.

- **Code and build tools** use [GPL-3.0-only](LICENSES/GPL-3.0-only.txt). When distributing binaries, follow the GPL’s corresponding source requirements.
- **Original contributions to translations, documentation, subtitles and artwork** use [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). Credit the project and contributors, indicate changes, use the material noncommercially and share adaptations alike.
- **Adobe Source Han Sans CN Bold** retains its [SIL Open Font License 1.1](fonts/LICENSE.txt).
- **Fusion Pixel 12px** is used in briefing previews and in-game experiments. See its [SIL Open Font License 1.1](fonts/fusion-pixel/OFL.txt) and [upstream notices](fonts/fusion-pixel/LICENSES).

Suggested credit for adapted text — [TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n) by Mikura Kyouka and contributors, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Describe your edits alongside the credit.
