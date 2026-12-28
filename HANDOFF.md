# Developer handoff

The maintainer paused the previous conversation to switch chats. Resume when asked. Read AGENTS.md first. Use DEVELOPMENT.md for individual procedures. Recheck the worktree before editing.

## Start here

The goal is a Simplified Chinese localization of Tiberian Sun and Firestorm. Prioritize movie subtitles, then core integration. Defer repeated visual checks to final QA. Communicate in Chinese, briefly describe each direction change and keep going unless a decision is needed. Commit verified milestones locally. Do not push.

At handoff the last implementation commit was b51c5e2. The working tree and the last verified preview have different coverage.

- The committed baseline has 19 paired base-game tracks and 440 cues. The review report flagged 22 lines for checking. The last baseline checks passed 60 Python tests and 1,292 native mask comparisons.
- The working tree also contained **26 untracked files** in translations/subtitles/, forming 13 additional pairs with 88 cues. Their stems were fs-gdi-evacuation, fs-gdi-riot, fs-nod-core, fs-nod-eva, fs-nod-tratos, gdi-artifacts, gdi-base-attack, gdi-old-base, nod-hammerfest, nod-mammoth, nod-missiles, nod-recruits and nod-tacitus-train. Their origin and verification status were not established in the previous chat. Preserve them. Check for concurrent edits and review them before staging anything. Do not assume the current README, generated reports or preview include these drafts.
- Start with `git status --short` and `git log -5 --oneline`. Check the current pairs with the commands below. Report verified coverage separately from drafts. Never use a blanket Git add.

## Current subtitle task

The next unpaired Nod clip was MOVIES02.MIX at byte offset 207346780 in the local English index, 1,995 frames at 15 fps (133 seconds). Reconfirm against the SHA-256 and frame count in local/SUN-video.csv. The previous chat listened through approximately 99 seconds and wrote no track for this clip. It starts with Hassan reporting Slavik's escape to Solomon, followed by a false news report about Slavik and Oxanna, then a conversation with CABAL and the approach to Benghazi. Listen through the end and align both languages from the start. Check for an existing digest before creating files.

Use the English installation next to the repository. On this workstation the relative argument is `../SUN`. Never use the old localization or its trainer. The ignored local/listen.py and local/addcues.py are possible workstation helpers. Inspect them before running, including any top-level writes. CSV row numbers depend on the index order. Never assume a helper is safe to rerun over existing tracks.

Keep context small. Use short audio excerpts, store drafts on disk immediately and print only counts, errors and relevant excerpts. Do not rely on chat tool variables surviving a new session. Keep original media, extracts, reports, screenshots and builds under ignored local/. Track English listening drafts with Chinese cues. Their schema, frame conventions and review commands are in DEVELOPMENT.md.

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

Choose the base game and start a new GDI campaign. The first spoken line starts around 17 seconds into the campaign movie. Ctrl+Shift+B toggles a separate briefing. The companion reads its own verified English 2.03 child and never writes game memory. Running Game.exe directly bypasses captions. Only the first GDI map has matching native resources in this copy. Stop before changing maps. Use a new name with tools.preview for a fresh copy.

The first two copies failed to display captions. In f9bb60b, early layer initialization, placement below the centered movie and the copied cnc-ddraw Game profile with nonexclusive=true worked at 1920×1080 on a 4K desktop. All 46 opening cues matched desktop samples in order with `--verify-captions`. Other movies and exclusive fullscreen remain unverified. Dialogs use thinner Fusion Pixel glyphs. The campaign selection screen sometimes shrinks into the upper left. Leave layout polish for final QA.

## Remaining work

Finish both campaigns and Firestorm subtitle coverage. Check short clips for late speech. Resolve ambiguous movie lengths before enabling affected tracks. Review the marked English lines, names and timings. Preserve the GDI finale callbacks and Nod slogans. Use 弥赛亚 for Messiah, 救世主 for savior, 猛犸 Mk.II, 赛博格 and 赛博格特种兵.

Automatic native map switching, battlefield and unit text integration, broad dialog coverage and release packaging remain incomplete. Offline proofs for 56 briefings, 57 isolated map packages and the unit catalog do not establish live coverage. Keep WIP status and both player READMEs synchronized. Check AGENTS.md for the remaining specific tests.
