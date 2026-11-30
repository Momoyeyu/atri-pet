<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="ATRI pet — A tiny high-performance companion for Kimi Work" src="assets/header-light.svg" width="100%">
</picture>

<p>
  <a href="https://github.com/Momoyeyu/atri-pet/releases/tag/v1.1.0"><img alt="release" src="https://img.shields.io/badge/release-v1.1.0-d98b9a?style=for-the-badge"></a>
  <a href="LICENSE"><img alt="license MIT" src="https://img.shields.io/badge/license-MIT-8296c9?style=for-the-badge"></a>
  <img alt="platform Kimi Work" src="https://img.shields.io/badge/for-Kimi%20Work-a895cf?style=for-the-badge">
</p>

<h3>把高性能的小小陪伴，放进你的桌面。 🌊</h3>

<p>
她会待机、工作、打瞌睡，也会被轻轻拎起。<br>
悬停静止即刻挣扎，挣扎 2 秒后挣脱跌落，松手也会跌落并爬起。<br>
<b>非官方同人桌宠 · 9 组动作 · 66 帧 · MIT</b>
</p>

<table>
  <tr>
    <td align="center"><b>日常待机</b></td>
    <td align="center"><b>悬挂拖动</b></td>
    <td align="center"><b>静止挣扎</b></td>
    <td align="center"><b>跌落恢复</b></td>
  </tr>
  <tr>
    <td align="center"><img alt="待机动作" src="assets/idle-preview.gif" width="180"></td>
    <td align="center"><img alt="悬挂动作" src="assets/running_left-preview.gif" width="180"></td>
    <td align="center"><img alt="挣扎动作" src="assets/resisting-preview.gif" width="180"></td>
    <td align="center"><img alt="跌落恢复动作" src="assets/failed-preview.gif" width="180"></td>
  </tr>
</table>

</div>

## ✨ 动作与手感

| 动作 | 帧数 | 说明 |
| --- | ---: | --- |
| `idle` | 8 | 日常待机、呼吸与眨眼 |
| `running_left` | 8 | 向左拖动时的悬挂摆动 |
| `running_right` | 8 | 向右拖动时的悬挂摆动 |
| `working` | 7 | 会话运行时的工作动作 |
| `waiting` | 7 | 等待审批或选择 |
| `failed` | 8 | 松手后的跌落与恢复，单次播放 |
| `idle_random_1` | 8 | 偶尔打瞌睡再醒来 |
| `idle_random_2` | 7 | 偶尔整理发饰 |
| `resisting` | 5 | 拎起后静止不移动时的悬空挣扎，挣扎 2 秒后自动挣脱跌落 |

**没有左右跑步动画。** 拖动由宿主窗口完成，皮肤负责悬挂、挣扎和跌落表现。桌面自由物理移动不在本版本范围内。

## 🌷 安装

前往 [**v1.1.0 Release**](https://github.com/Momoyeyu/atri-pet/releases/tag/v1.1.0)，下载并解压 `atri-pet-v1.1.0.zip`，或克隆：

```bash
git clone https://github.com/Momoyeyu/atri-pet.git
```

在 Kimi Work 中打开解压目录，把 `atri` 文件夹交给 Kimi，并发送：

> 请安装当前目录下 `atri` 文件夹中的桌宠，并在安装后告诉我结果。

然后前往 **设置 → 桌面宠物**，选择 **「ATRI · 亚托莉」**。

安装目录只应包含 `pet.json` 和 `spritesheet.png`。请使用支持自定义 spritesheet 桌宠的 Kimi Work 版本。

### 启用拖动与挣扎补丁

标准动作安装后可用；要启用本文的悬挂、静止挣扎和松手跌落逻辑，在安装完成后运行：

```bash
python3 scripts/enable_atri_drag.py
```

脚本会寻找已安装的 `atri`，备份原 `index.html`，再应用拖动补丁。重复执行不会重复修改。

macOS 使用默认目录；其他环境可指定：

```bash
python3 scripts/enable_atri_drag.py --widgets-root "/path/to/blueprint/widgets"
```

完成后隐藏再显示桌宠。左右拖动时悬挂摆动，停住不移动即立刻挣扎，挣扎 2 秒后挣脱跌落并爬起；中途松手也会立即跌落恢复。开启“减少动态效果”时不播放这些动画。

## 📦 文件结构

```text
atri-pet/
├── atri/
│   ├── pet.json
│   └── spritesheet.png
├── assets/                       # 头图与动画预览
├── scripts/
│   ├── enable_atri_drag.py       # 拖动逻辑补丁
│   └── make_previews.py          # 重新生成 GIF 预览
├── LICENSE                       # MIT
├── NOTICE.md                     # 非官方同人与原作来源
└── README.md
```

<details>
<summary><b>展开完整图集</b></summary>
<img alt="ATRI 桌宠完整图集" src="assets/spritesheet-preview.png" width="100%">
</details>

## 💜 许可与来源

本仓库新增代码和生成素材以 [MIT License](LICENSE) 发布，不使用 CC BY-NC，也不附加其他许可限制。

原作角色与相关知识产权归各自权利人所有。角色原案为 **Yusano、基4**。本项目是非官方同人作品，不代表原作或相关权利人的认可、合作或背书。来源与修改说明见 [`NOTICE.md`](NOTICE.md)。

---

<div align="center">
愿你的桌面也有一点海浪和好心情。 🌊
</div>
