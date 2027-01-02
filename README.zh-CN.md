# 《泰伯利亚之日》与《火风暴》简体中文汉化

**EA has not endorsed and does not support this product.**

本项目未经 EA 背书，也不受 EA 支持。

[English](README.md) · [下载 v1.0.0 正式版](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/releases/tag/v1.0.0) · [更新说明](releases/v1.0.0.md) · [反馈问题](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/issues)

这是面向《命令与征服：泰伯利亚之日》及资料片《火风暴》的免费简体中文补丁。可以从原版菜单开始四条战役，也可以直接选关或和电脑打一场遭遇战。保留英文语音和原版音乐。补丁不含游戏本体。

## 开始游戏

1. 准备 [ModDB 提供的 EA 免费英文版 2.03（含《火风暴》）](https://www.moddb.com/games/cc-tiberian-sun/downloads/cc-tiberian-sun-with-firestorm-free-full-game)。需要 64 位 Windows、.NET Framework 4.8 和系统代码页 936（简体中文）。无需 Python。
2. 从发布页下载 **`TS-Chinese-v1.0.0.zip`**，把压缩包内的全部内容解压到 `SUN`。确认下表中的三个程序位于同一目录。无需下载源码包。
3. 双击 **`TS-Chinese.exe`**。首次启动会校验英文版并在本机生成中文资源，请稍候。

| SUN 根目录中的程序 | 用途 |
| --- | --- |
| `TS-Chinese.exe` | 正常进入中文主菜单，开始战役、读档或玩遭遇战 |
| `TS-Missions.exe` | 打开中文选关器，直接启动指定任务 |
| `Game.exe` | 进入原英文版 |

**从试玩版升级**　退出游戏，把整个旧 `TS-Chinese` 文件夹移到 `SUN` 外备份，再解压新版并替换根目录中的补丁程序。首次中文启动成功后，需要旧进度时只复制备份中 `game` 下的存档文件到新 `TS-Chinese/game`。请保留备份，旧存档的分支进度不会自动修正。

[安装、升级与卸载](TS-Chinese.txt) · [常见问题与反馈](PLAYTEST.zh-CN.md) · [开发与构建](DEVELOPMENT.md#windows-patch-build) · [开发者引导测试](DEVELOPMENT.md#guided-playtest)

## 汉化内容

| 游玩环节 | 已实现的内容 |
| --- | --- |
| 菜单与设置 | 两作主菜单、游戏和滚屏速度、画质、音量、音乐、快捷键分组及命令说明，常用存读档和确认提示 |
| 四条战役 | 57 个任务地图标题、56 份简报、126 个任务目标、本体选关地图的区域情报和任务结算。战场按 Esc → 查看简报，可重读目标 |
| 影片 | 本体 37 段、《火风暴》20 段，共 1,177 条中文字幕，保留原声。可查阅[中英字幕对照](translations/subtitles/) |
| 战场 | 246 条按地图触发的任务提示、离子风暴和电力不足警告。悬停可查看单位、建筑、矿物、未探索区域和电力收支 |
| 建造栏 | 264 个单位与建筑名称、7 种支援技能、28 张战役地图中的 59 处专用名称。图标用短名，支援技能悬停显示全名，普通生产项保留价格与队列数字 |
| 遭遇战 | 阵营、颜色、规则、随机地图参数和生成提示，建造栏及战后统计。地图专名保留英文 |

## 游戏实拍

战役结算图中的 10 秒用时来自开发测试。玩家补丁沿用原版胜利条件。

| Nod 遭遇战建造栏与支援技能 | 遭遇战结算 |
| --- | --- |
| ![猎杀者、多弹头导弹、化学导弹和电磁脉冲图标](docs/screenshots/skirmish.png) | ![双方损失、击杀、经济、得分和用时](docs/screenshots/skirmish-score.png) |

| 影片字幕与战场提示 | 建造栏图标 |
| --- | --- |
| <img src="docs/screenshots/subtitles.png" width="660" alt="影片下方的中文字幕"><br><img src="docs/screenshots/prompt.png" width="660" alt="展开基地车的操作提示"> | <img src="docs/screenshots/sidebar.png" width="220" alt="两列图标上的中文单位和建筑名称"> |

| 《火风暴》战役选择与难度设置 | 快捷键分组、命令与说明 |
| --- | --- |
| ![《火风暴》战役“孤注一掷”和“浴火重生”及难度滑块](docs/screenshots/campaign.png) | ![设置书签 2 的说明和当前快捷键 Ctrl+F10](docs/screenshots/hotkeys.png) |

| 《泰伯利亚之日》GDI 首关 | 《火风暴》Nod 首关 |
| --- | --- |
| ![绿色简报列出恢复基地运作的三项目标](docs/screenshots/gdi.png) | ![红色简报列出夺回 CABAL 核心的三项目标](docs/screenshots/nod.png) |

| GDI 第三关的两个可选区域 | GDI 首关任务结算 |
| --- | --- |
| ![鼠标悬停时下方显示所选区域的中文情报](docs/screenshots/regions.png) | ![中文任务效率、战损、剩余资金与任务用时](docs/screenshots/score.png) |

## 选关、画面与操作

- **按剧情游玩**　从中文主菜单开始。原版战役出现选关地图时，悬停在目标区域可读情报。《火风暴》前八关按原作设定跳过地图，结算后直接续关。
- **直接选关（实验功能）**　打开 `TS-Missions.exe`，按序号选战役和任务，或输入 [任务编号](translations/mission-titles.zh-CN.json)，例如 `GDI3B`。回车默认普通难度，再按回车启动。输入 `0` 返回、`Q` 退出。直接选关会跳过启动徽标，保留任务影片。部分分支共用影片。放弃任务后返回选关器。也可在 `SUN` 运行 `TS-Chinese.exe --mission GDI3B --difficulty normal`，难度支持 `easy`、`normal`、`hard`。中途开局无法还原此前的分支标记，多条路线共用地图时默认走第一条。
- **分辨率与存档**　中英文共用根目录的 `SUN.INI` 和 `KEYBOARD.INI`，中文存档独立保存在 `TS-Chinese/game`。建议 1920×1080，保留 `StretchMovies=no`。达到 1280×960 时，居中的 640×400 全屏影片自动放大到 1280×800，字幕在下方。较低分辨率保留原尺寸，菜单和小窗通话不放大。
- **右键拖动**　默认鼠标模式（`ScrollMethod=0`）下按实际时间滚屏，游戏加速时拖动手感更稳定。可在游戏内调整滚屏速度。想恢复原版手感，在 `TS-Chinese/settings.ini` 的 `[Scrolling]` 下设 `RealTimeDrag=no` 并重启。屏幕边缘滚动保持原样。

## 已知限制

- 仅支持上述英文版。请保留原始文件和 18 张独立的资料片地图。其他发行版、修改过的程序和第三方模组未经验证。部分联机界面、按键名和未匹配的名称仍显示英文。800×600 下部分窗口可能移到左上角。
- 少量任务提示跨地图触发时可能乱码。另有 168 条未确认触发条件的原版提示保留英文。直接选关、旧存档续关和部分支援技能提示仍需更多实测。
- 影片听译与时间轴仍在校对。5 段小窗通话及独占全屏未充分验证，安装影片仅有离线字幕。Direct3D 9 下另有 7 张地图、24 段剧情语音的实验字幕，配对和时机仍待核对。常规 EVA、CABAL 警报不加字幕。

## 权利与使用

本汉化遵循[《命令与征服》系列模组指南](https://www.ea.com/games/command-and-conquer/news/modding-faq)，免费、非商业分发。游戏素材及商标归各自权利人所有。项目许可不涵盖截图中的游戏素材或原游戏对白。请勿公开 `local/` 中的生成文件。

各项许可的适用范围见[许可说明](LICENSE)。

- **代码和构建工具**采用 [GPL-3.0-only](LICENSES/GPL-3.0-only.txt)。分发二进制文件时，须遵守 GPL 关于提供对应源码的要求。
- **译文、文档、字幕和美术中的原创贡献**采用 [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)。请注明项目和贡献者，说明改动，仅限非商业性使用，改编作品须以相同方式共享。
- **Adobe 思源黑体 CN 粗体**保留其原有的 [SIL 开放字体许可证 1.1](fonts/LICENSE.txt)。
- **融合像素 12px** 用于简报与游戏内文字，详见 [SIL 开放字体许可证 1.1](fonts/fusion-pixel/OFL.txt) 及[上游许可声明](fonts/fusion-pixel/LICENSES)。

改编文本时可参考此署名格式——[TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n)，Mikura Kyouka 及项目贡献者，[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。请在署名旁说明具体改动。
