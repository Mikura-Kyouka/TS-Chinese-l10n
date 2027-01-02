# 《泰伯利亚之日》与《火风暴》简体中文汉化 · WIP

**EA has not endorsed and does not support this product.**

本项目未经 EA 背书，也不受 EA 支持。

[English](README.md) · [开发指南（英文）](DEVELOPMENT.md)

本项目为《泰伯利亚之日》和资料片《火风暴》提供简体中文试玩补丁，涵盖菜单、战役简报、战场提示和影片字幕。汉化仍在校对中，补丁不含游戏本体。

## 安装与启动

1. 准备 [ModDB 上的 EA 免费英文版 2.03（含《火风暴》）](https://www.moddb.com/games/cc-tiberian-sun/downloads/cc-tiberian-sun-with-firestorm-free-full-game)。保留 `SUN` 中的原文件和 18 张独立的资料片地图。其他版本的 `Game.exe` 可能不兼容。
2. 从 [Releases](https://github.com/Mikura-Kyouka/TS-Chinese-l10n/releases) 下载玩家补丁 ZIP，将全部内容解压到 `SUN`。确认 `TS-Chinese.exe` 与 `Game.exe` 位于同一目录。游玩无需下载 `-source.zip`。
3. 从 `SUN` 启动 **TS-Chinese.exe** 进入中文游戏，或启动 **Game.exe** 进入英文游戏。首次中文启动会校验游戏并准备资源。

需要 64 位 Windows、.NET Framework 4.8 和系统代码页 936（简体中文）。无需安装 Python。初始化后约占 13 MiB，存档另计。

**设置与存档**　中英文共用根目录的 `SUN.INI`（含分辨率）和 `KEYBOARD.INI`。中文存档位于 `TS-Chinese/game`。更新前请退出游戏，将整个 `TS-Chinese` 文件夹移出 `SUN` 备份。v0.2 的独立设置不会自动迁移。

默认鼠标模式（ScrollMethod=0）下，右键拖动按实际时间滚屏，速度仍可在游戏内调整。要恢复原版手感，请在 TS-Chinese/settings.ini 的 [Scrolling] 下设置 RealTimeDrag=no 并重启游戏。屏幕边缘滚动保持原样。

[安装与卸载](TS-Chinese.txt) · [试玩与反馈](PLAYTEST.zh-CN.md) · [开发与构建（英文）](DEVELOPMENT.md#windows-patch-build) · [开发者引导测试](DEVELOPMENT.md#guided-playtest)

**实验性战役选关**　在独立测试副本双击 **TS-Missions.exe**。输入战役序号和任务序号，或直接输入任务编号。难度按回车选普通，再按回车启动。输入 0 返回，Q 退出。选关启动时应跳过徽标和版本片头，播放所选任务对应的剧情影片。部分分支共用影片。确认放弃任务后应退出游戏并回到选关列表。

也可在 SUN 目录运行 `TS-Chinese.exe --mission GDI3B --difficulty normal`。任务编号见[任务列表](translations/mission-titles.zh-CN.json)，可省略 .MAP。难度可选 easy、normal（默认）、hard。参数仅用于本次启动。直接选关不还原前置任务的标记，同一地图有多条路线时默认使用原版列表中的第一条。旧存档不会自动修正进度。正常双击仍使用原菜单。

## 游戏实拍

截图来自实机测试，点击可查看原图。配套的 `-source.zip` 不含图库。

| 影片字幕与战场提示 | 建造栏图标 |
| --- | --- |
| <img src="docs/screenshots/subtitles.png" width="660" alt="影片下方的中文字幕"><br><img src="docs/screenshots/prompt.png" width="660" alt="展开基地车的操作提示"> | <img src="docs/screenshots/sidebar.png" width="220" alt="两列图标上的中文单位和建筑名称"> |

| 《火风暴》战役选择与难度设置 | 快捷键分组、命令与说明 |
| --- | --- |
| ![《火风暴》战役“孤注一掷”和“浴火重生”及难度滑块](docs/screenshots/campaign.png) | ![设置书签 2 的说明和当前快捷键 Ctrl+F10](docs/screenshots/hotkeys.png) |

| 《泰伯利亚之日》GDI 首关 | 《火风暴》Nod 首关 |
| --- | --- |
| ![绿色简报列出恢复基地运作的三项目标](docs/screenshots/gdi.png) | ![红色简报列出夺回 CABAL 核心的三项目标](docs/screenshots/nod.png) |

战役中按 Esc，选择“查看简报”可重读任务目标。简报沿用游戏原有的阵营配色、逐字显示和操作按钮。

### v0.4.0-alpha 新增选关情报与任务结算

| GDI 第三关的两个可选区域 | GDI 首关任务结算 |
| --- | --- |
| ![鼠标悬停时下方显示所选区域的中文情报](docs/screenshots/regions.png) | ![中文任务效率、战损、剩余资金与任务用时](docs/screenshots/score.png) |

本体战役中，将鼠标移到目标区域即可查看中文情报。已在开发副本中实测 GDI 多区域切换和结算，Nod 长文本仍待复核。《火风暴》双方战役前八关按原版设定跳过选关地图。结算图中的 10 秒来自开发测试用的自动胜利，玩家补丁不改胜利条件。

## 汉化范围与已知问题

- **菜单与设置**　已汉化两作主菜单、游戏和卷屏速度、画质、音量、音乐及快捷键说明。遭遇战颜色和随机地图的地形、环境、时段、尺寸选项使用独立中文字库。已翻译联网规则标签和显示模式确认提示。按键名、地图名、部分网络设置及确认提示仍可能显示英文。切换菜单时“退出”可能短暂显示为英文。部分标点或扩展字符可能显示异常。快捷键说明框内有一圈细边框。
- **战役与存档**　已初译 57 个地图标题、56 份简报和 126 个任务目标。四条战役首关均已查看中文简报。已抽查中文默认存档名，完整保存、读取及跨关流程仍待验证。
- **战场提示**　414 条非空提示均有初译，其中 246 条按地图触发器显示。意外跨图触发时可能出现乱码。离子风暴警告另有译文。
- **战场语音字幕（试验）**　另外选用 29 条译文，为 7 张地图的 24 段语音添加中文字幕。使用 Direct3D 9 时显示在战场下方。配对依据是地图脚本和语音说明，尚待复听和实机校时。其余 139 条暂未启用。
- **侧栏图标**　已初译 264 个单位和建筑名称及 7 个支援技能名称，另有 28 张地图中的 59 处专用名称。开启图标文字后，中文名显示在图标上，悬停仍显示价格。未匹配或排不下的名称保留原文。
- **生产与超级武器**　已加入“就绪”“暂停”等五个中文状态，仍待实测。队列数量沿用原有数字格式。
- **影片字幕**　本体 37 段和《火风暴》20 段影片共 1,177 条初译。已抽查两作 GDI 开场，修订了《火风暴》Nod 议会片段的时间轴。5 段小窗通话及独占全屏仍待验证。安装片仅有离线字幕。[英文听写稿与中文字幕](translations/subtitles/)可逐条对照，听写可能有误。

建议使用 **1920×1080** 并关闭 `StretchMovies`。分辨率达到 1280×960 时，居中的 640×400 全屏影片自动放大至 1280×800，字幕在下方显示。分辨率不足时保留原尺寸。菜单和小窗通话不放大。800×600 下战役选择框可能缩到左上角。

反馈时请注明游戏版本、阵营、关卡和出现问题的位置。字幕问题请附大致时间和听到的台词。请隐去个人路径，只分享原始玩家补丁包，不要转发游戏目录、影片或存档。

## 权利与使用

本汉化遵循[《命令与征服》系列模组指南](https://www.ea.com/games/command-and-conquer/news/modding-faq)，计划免费、非商业分发。游戏素材及商标归各自权利人所有。项目许可不涵盖截图中的游戏素材或原游戏对白。请勿公开 `local/` 中的生成文件。

各项许可的适用范围见[许可说明](LICENSE)。

- **代码和构建工具**采用 [GPL-3.0-only](LICENSES/GPL-3.0-only.txt)。分发二进制文件时，须遵守 GPL 关于提供对应源码的要求。
- **译文、文档、字幕和美术中的原创贡献**采用 [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)。请注明项目和贡献者，说明改动，仅限非商业性使用，改编作品须以相同方式共享。
- **Adobe 思源黑体 CN 粗体**保留其原有的 [SIL 开放字体许可证 1.1](fonts/LICENSE.txt)。
- **融合像素 12px** 用于简报预览和游戏内实验，详见 [SIL 开放字体许可证 1.1](fonts/fusion-pixel/OFL.txt) 及[上游许可声明](fonts/fusion-pixel/LICENSES)。

改编文本时可参考此署名格式——[TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n)，Mikura Kyouka 及项目贡献者，[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。请在署名旁说明具体改动。
