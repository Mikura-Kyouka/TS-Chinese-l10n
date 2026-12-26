# Tiberian Sun and Firestorm · Simplified Chinese patch

[简体中文](README.zh-CN.md)

This project is in development. There is no installable release yet. Keep your original game files unchanged.
The Chinese main menus work in our English 2.03 test copy of both games. The transition can briefly show “Exit” in English. Other dialogs, campaigns and subtitles are outside this preview. The experimental DLL can display garbled text.


## Try the menu preview

The builder loads the bundled Source Han Sans CN Bold privately. No font installation is needed. [Font license](fonts/LICENSE.txt)

1. Make a separate working copy of the English game. On Windows with Python 3.10+ installed, open PowerShell in this project and run the command below with your copy’s path.
2. Copy the 44 PCX files from `local/menu` next to the copy’s Game.exe. Stop if files would be overwritten. Keep the original Language.dll and GMENU.MIX.
3. Launch the copy and select either game. To undo, remove only the files you added or use the original installation.

```powershell
py -3 menu.py "C:\Games\SUN"
```

[Developer guide](DEVELOPMENT.md)
