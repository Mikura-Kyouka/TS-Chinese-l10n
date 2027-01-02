# Developer handoff

## Stable release

The v1.0.0 player guides cover both games, upgrades and optional mission selection. Keep the selector marked experimental. The two new Nod screenshots show the skirmish sidebar and results, not a live check of the latest support tooltip fix.

## Random maps

The maintainer reported no remaining issues with random-map setup and cameo names at 1080p on EA English 2.03. The Nod Hunter Seeker tooltip still showed English. Check the new support tooltip route when available, together with ordinary prices and clearing near the bottom of the sidebar.

## Setup prompts

Pending on EA English 2.03 at 1080p. Check empty nickname, duplicate game name, both confirmation buttons and the modified-map warning when encountered. Keep original map names. These changes also affect multiplayer dialogs.

## Skirmish results

Pending at 1080p on EA English 2.03. Finish or surrender a skirmish and check the [results](DEVELOPMENT.md#skirmish-results) if displayed. Check that names, numbers and the next campaign score remain legible.

## Battlefield labels

On EA English 2.03, check the new labels at 1080p with ToolTips enabled. Hover unexplored terrain and the power bar, compare both totals before and after switching off a power plant, and watch for the existing low power message. Check a sidebar price and an enemy tooltip separately. These checks are pending. Primary building labels 8 and 9 still need a confirmed display path.

## Single-player resource review

Check the new [single-player messages](DEVELOPMENT.md#standard-profile) in a disposable campaign. Verify a new save, overwrite cancellation, loading and replay after defeat. Never delete a real save. The resource audit compares installed text and does not establish live rendering.

## v0.5.1-alpha

The maintainer confirmed [battlefield hover names](DEVELOPMENT.md#battlefield-tooltip-preview) on FSGDI02 at 1080p. Direct-start victory played the next movie but returned to FSGDI01 after an error. The maintainer then confirmed successful entry into FSGDI03 from a fresh corrected direct start with accelerated victory. Check restart and Nod separately. Old saves retain their previous stage.

The maintainer approved the [right-drag timing preview](DEVELOPMENT.md#right-drag-timing-study). Batch the remaining packaged checks with the next playtest. Leave maxgameticks unchanged.

## v0.5.0-alpha

Start a fresh GDI11A from TS-Missions.exe. Check Firestorm Defense and EMP icon labels, save to a new slot, then verify the next region leads to GDI12A. The previous run loaded GDI2A. Test a restart separately. Old saves retain the old stage. The new stage, icons and save prompts need live confirmation.

[Direct mission launch](DEVELOPMENT.md#direct-mission-launch) is experimental. The first build reached GDI3B and FSNOD03. The next logs confirmed startup skips and native quit for GDI3B, GDI1A and GDI10B but all played the same 2716-frame opener. Check the new GDI3B (581 frames) and GDI10B (1077 frames) movie overrides against GDI1A (2716 frames). Retest both from TS-Missions.exe for logo and title skipping, mission movie playback and return to the console after abort. Retest a plain launch separately. Check whether previous mission flags are required. Do not assume a mid-campaign start reproduces an existing playthrough.

The [dialog page prototype](DEVELOPMENT.md#private-dialog-page-experiment) displayed the skirmish nickname and terrain labels. The color list exposed a separate bitmap path. The combo page passed all eight colored rows and the collapsed sky blue selection in the private preview. Random map defaults and the expanded time list also rendered correctly. The 16 terrain labels now use the standard page with CP936 resource text. Check them again outside the private preview with the expanded environment and size lists.

Check dialogs 199 and 217 for clipped labels and automatic display restoration. Use the [grouped checks](PLAYTEST.md) with the standard patch. The maintainer wants English multiplayer map names. Leave the 39 private title drafts inactive and skip map title experiments.

Prioritize remaining interface gaps over system speech. Check map selection buttons and the abort prompt alongside the next campaign test. See the [dialog audit](DEVELOPMENT.md#dialog-glyph-budget).

Keep routine alerts without subtitles. The first 24 experimental campaign captions are selected independently of the historical review groups. Keep any remaining 139 draft IDs inactive pending evidence.

Use tools.speech_review with a local XCC Mixer catalog to prioritize the 116 outstanding IDs. Check FSNOD08 speech 477 and resolve the competing claims for 528 before changing any candidate spans.

See the [trigger and status audit](DEVELOPMENT.md#campaign-trigger-and-sidebar-audit). Batch the five sidebar states with the next live check. Compare private probe observations with actual playback. Prioritize FSGDI07 speech 483 and check whether it names two Disruptors. The 52 draft matches have no listening confirmation.

Read [repository rules](AGENTS.md) and [release checks](DEVELOPMENT.md#windows-patch-build). Work from the indexed driver revision. Do not include unrelated changes from the working tree.

## v0.4.0-alpha

The standard Chinese entry now includes campaign region descriptions and score labels. The separate [root executable preview](DEVELOPMENT.md#root-executable-preview) and quick wins remain developer-only.

At 1920×1080 on ModDB EA 2.03 with cnc-ddraw and ACP 936 the maintainer confirmed GDI results, Phoenix and repeated changes between both GDI third-mission regions. Firestorm Nod went directly from results to a movie as expected. These checks used the accelerated preview. See the [evidence and test commands](DEVELOPMENT.md#score-preview).

## Private font experiment

Run [the multi-page briefing test](DEVELOPMENT.md#multi-page-briefing) separately from the player ZIP. The GDI1A stress fixture intentionally combines the opening paragraphs of three missions. Append --transition to the prepared preview command for a delayed GDI1A win. The maintainer confirmed two correct openings and a clean switch to the normal GDI2A briefing. The x86 selector passed three simulated openings, including inserted whitespace.

The 1080p GDI1A experiment selected both pages during reveal and the native capture showed the three paragraphs. Redraw remains unconfirmed. The maintainer confirmed [mixed-script alignment](DEVELOPMENT.md#mixed-script-alignment) in the normal FSNOD01 prompt and briefing at 1080p.

## Battlefield prompt research

The [offline audit](DEVELOPMENT.md#per-message-font-experiment) verified all 414 drafts with independent font pages. The native table translates 246. Another 29 drafts supply separate speech captions. The game copies and requeues wrapped lines. Before any live changes, verify how to retain the ID across queue insertion, redraw and expiry. The simulated queue supplies that ID explicitly. Do not infer trigger assignments from matching numbers in unrelated actions.

## Next checks

1. Use a fresh player ZIP on a disposable copy. Check normal progression, both language entries, shared settings, Chinese save isolation and reloading. Never use a quick-win copy for this check.
2. Check base Nod colors, long description 803, score string 17 and the next visible briefing. Firestorm skips selection after missions 1–8.
3. Check the Firestorm GDI storm warnings, retimed Nod council, five small video messages and exclusive fullscreen. Review SIZZLE1 near 22 seconds. Check long sidebar labels and keyboard help on both palettes.
4. Keep original files and local catalogs private. The maintainer handles remote publication.
