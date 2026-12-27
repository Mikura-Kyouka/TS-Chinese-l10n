# 《泰伯利亚之日》与《火风暴》简体中文汉化 · WIP

**EA has not endorsed and does not support this product.**

本项目未经 EA 背书，也不受 EA 支持。

[English](README.md) · [开发指南（英文）](DEVELOPMENT.md)

这是一个仍在开发中的非官方汉化项目。**目前仅提供主菜单预览**，尚无安装包或完整补丁。请自备能正常运行的英文版游戏及《火风暴》资料片。

## 当前进度

| 内容 | 进度 |
| --- | --- |
| 主菜单 | 已在英文 2.03 版本体和资料片中实测。转场时可能短暂显示英文“Exit”。 |
| 对话框 | 独立实验版已在本体和资料片中显示中文战役选择与遭遇战控件。中文难度选项已在《火风暴》中实测。本体 Nod 任务中已查看暂停、载入、保存、删除和放弃任务界面的中文控件，未实际写入或删除存档。 |
| 战役文本 | 已初译 57 个地图标题、56 份简报和 126 个任务目标。独立实验已在本体 GDI、Nod 第一关及《火风暴》GDI 第一关逐字显示中文简报。原版 ASCII 字形保留，其他扩展字符可能受影响。主菜单预览不包含此实验。 |
| 影片字幕 | 目前仅能建立影片索引，尚未实现中文字幕播放。 |

对话框实验版依赖 Windows 代码页 936，可能导致其他文字乱码。战役名称、地图名称和颜色选项仍为英文。下方主菜单预览不包含实验性 DLL、对话框字库或战役译文。

## 试用中文主菜单

1. 在 Windows 上单独复制一份游戏，确认副本能正常启动后退出游戏。请保留原安装不动。
2. 安装 Python 3.10 或更高版本后，在仓库根目录打开 PowerShell。将示例路径替换为副本中 `Game.exe` 所在的目录，运行以下命令。

   ```powershell
   py -3 menu.py "C:\Games\SUN"
   ```

3. 构建成功后，**只将 `local/expand99.mix`** 复制到副本的 `Game.exe` 旁。若已有同名文件，请停止操作。保留原有的 `Language.dll` 和 `GMENU.MIX`。
4. 启动副本，选择本体或资料片。要撤销预览，请先退出游戏，再移除本次添加的 `expand99.mix`。

构建工具会检查英文菜单资源包是否受支持，并在运行时加载随附字体，无需安装字体。若提示资源包不受支持，反馈时请注明游戏版本和报错信息。请隐去个人路径，不要上传游戏文件、存档或生成的资源包。

## 权利与使用

本汉化遵循[《命令与征服》系列模组指南](https://www.ea.com/games/command-and-conquer/news/modding-faq)，计划免费、非商业分发。游戏素材及商标归各自权利人所有。请勿公开 `local/` 中的生成文件。

各项许可的适用范围见[许可说明](LICENSE)。

- **代码和构建工具**采用 [GPL-3.0-only](LICENSES/GPL-3.0-only.txt)。分发二进制文件时，须遵守 GPL 关于提供对应源码的要求。
- **译文、文档、字幕和美术中的原创贡献**采用 [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)。请注明项目和贡献者，说明改动，仅限非商业性使用，改编作品须以相同方式共享。
- **Adobe 思源黑体 CN 粗体**保留其原有的 [SIL 开放字体许可证 1.1](fonts/LICENSE.txt)。
- **融合像素 12px** 用于简报预览和游戏内实验，详见 [SIL 开放字体许可证 1.1](fonts/fusion-pixel/OFL.txt) 及[上游许可声明](fonts/fusion-pixel/LICENSES)。

改编文本时可参考此署名格式——[TS-Chinese-l10n](https://github.com/Mikura-Kyouka/TS-Chinese-l10n)，Mikura Kyouka 及项目贡献者，[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。请在署名旁说明具体改动。
