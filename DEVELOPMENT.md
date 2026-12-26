# Development and testing

Use Windows and Python 3.10 or later. Both scripts use the standard library. Run from the repository root with the path to an English installation.

```powershell
py -3 ts_l10n.py "C:\Games\SUN"
py -3 video_index.py "C:\Games\SUN"
```

## Language resources

The builder accepts Language.dll with SHA-256 `ab40933f572103663900afb4a1d93ca31d8dcf05752a612ca2e6e4c0ebe660e6`. It writes US English resource slots (1033). Check the language, control order and source text before supporting another binary.

Look up keys in local/en.json and edit zh-CN.json in UTF-8. Dialog keys encode dialog ID, zero-based control index and control ID, or use the title suffix. String keys use the string ID. The 1,434 extracted entries cover dialog and string resources only. Track mission text, unit names and terminology separately with faction and scenario context.

Rebuild after editing. The builder checks GBK encoding and common format specifiers, reads back local/Language.dll and restores the original strings in memory for a byte comparison against the source blocks. An unchanged source and a successful round trip do not guarantee correct display.

## In-game checks

1. Use a separate, working English copy with Firestorm. Record the English baseline, then replace only the copy's Language.dll with the generated file. Keep other settings fixed.
2. Inspect 开始战役, 遭遇战 and 查看简报 in normal, hover and pressed states. Check centering, clipping and glyphs. Check 任务完成 separately as a string-table example.
3. Dialog 226 has six owner-drawn buttons (BS_OWNERDRAW). If labels remain English, verify the loaded module and look for image-based labels. For corrupted text, check code page conversion, multibyte handling and glyph coverage before choosing a redistributable font.

## Video

The scanner writes local/*-video.csv with WVQA header offsets, dimensions, frame counts, frame rates, estimated durations and SHA-256 hashes. Clips can repeat. Match identical hashes first and check different encodes visually before sharing timings. Offsets do not establish mission names.

For a subtitle prototype, start with one clean clip, time dialogue by frame and compare one and two lines rendered at output resolution. In-game subtitle playback is pending.
