<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

让金融历史拥有电影般的表现力。

[简体中文](README.md) · [English](README.en.md) · [SSE-02](SSE-02.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

**ChartFlare** 把行情 CSV、历史事件和音乐节拍编排成 9∶16 竖屏短片。镜头沿价格折线跟拍，突破时绽放烟花，下挫时落雷，最后拉远看完整段行情。

[下载项目 ZIP（含有声演示）](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [快速开始](#快速开始) · [导入纳指](#导入纳指) · [分层音效](#分层音效) · [推荐歌单](#推荐歌单)

![海风指数分镜，依次展示上涨、突破、雷击和全景](storyboard.png)

**先听一遍。** 下载 ZIP 并解压，进入 `chartflare-main` → `docs`，双击 `index.html`，再点 **Play**。无需安装 Python。

在虚构的「海风指数」里，第 10 秒出现“台风逼近，全场停机”，第 11.25 秒价格从 79 跌到 61，闪电和雷声随之落下。把标题和下跌分开两拍多，观众就有时间读完新闻。

网页用简化图表播放《Tideglass》和五种录音混成的音轨。完整跟拍、粒子和闪电动画请看本地导出的 MP4。想让本地成片也用上这五种录音，见[分层音效](#分层音效)。

## 快速开始

安装 Python 3.10 或更高版本，[下载项目 ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) 并解压。在包含 `starter.py` 的目录打开终端，运行以下两行。

```sh
python -m pip install -r requirements.txt
python starter.py
```

打开终端打印的 `chartflare-*` 文件夹，播放 **`film.mp4`**。这是一支约 20.6 秒的竖屏短片，默认使用 108 BPM 的《Tideglass》和合成音效。每次运行都会新建文件夹。安装依赖后可离线渲染，无需 API 密钥。

## 一键生成素材包

同一文件夹还包含配乐 `Tideglass.wav`、轻涨低鼓 `lift.wav`、突破焰火 `burst.wav` 和下挫雷声 `strike.wav`。这四个 WAV 都由代码合成，可单独使用。

| 想做什么 | 在项目目录运行 | 输出 |
| --- | --- | --- |
| 只生成配乐与音效 | `python starter.py --audio-only` | 新文件夹中的四个 WAV |
| 快速检查四帧分镜 | `python preview.py` | `preview.png` |
| 单听音效与画面的配合 | `python market_cinema.py` | 无背景音乐的 `demo.mp4` |

## 导入纳指

从 [FRED 下载纳斯达克综合指数 CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM)，保存为项目目录中的 `NASDAQCOM.csv`，然后运行以下命令。

```sh
python starter.py --nasdaq NASDAQCOM.csv
```

程序按交易日序号等距选取最多 45 个收盘价，压缩到 33 拍。它只标注幅度至少 2.5% 的较大区间变化，可能漏掉区间内的高低点。生成的 `sampled.csv` 留空新闻栏，方便你核实事件后自行补充。发布前请查看 [NASDAQCOM 来源与使用说明](https://fred.stlouisfed.org/series/NASDAQCOM)。仓库不附带第三方行情文件。

## 制作自己的作品

复制 [example.csv](example.csv) 为 `story.csv`，填入自己的行情、事件与节拍，用 UTF-8 保存。以下命令导出带音效的初剪，添加配乐请展开进阶指南。

```sh
python market_cinema.py story.csv --title "我的市场故事" -o first-cut.mp4
```

支持自定义音乐、视频分辨率、帧率与节拍。详细参数见下方。

<details>
<summary><b>进阶指南 · 数据格式、音乐、高清导出</b></summary>

### CSV 格式与时间轴

复制 [example.csv](example.csv) 为 `story.csv`，替换为经核验、已取样的数据。用 UTF-8 保存。

```csv
date,close,low,high,beat,event,effect
2024-01-02,10,9,11,0,第一座工厂投产,
2024-02-05,14,10,15,4,首批订单交付,lift
2024-03-06,22,13,23,8,,burst
2024-04-09,16,15,22,12,产线临时停工,strike
```

| 字段 | 含义 |
| --- | --- |
| date | 日期 YYYY-MM-DD，严格递增 |
| close | 正数收盘价，全片统一单位与复权口径 |
| beat | 端点到达这一行的拍号，从 0 开始，允许小数 |
| low / high | 可选，采样区间真实最低与最高。空值用收盘价代替 |
| event | 可选，最多 34 字，抵达本行时出现并保留至下一条事件 |
| effect | 可选，轻涨 lift、突破 burst、下挫 strike，首行留空 |

```sh
python preview.py story.csv --title "海风计划" --bpm 104 -o story.png
python market_cinema.py story.csv --title "海风计划" --bpm 104 -o story.mp4
```

拍号决定时间。第 8 拍在 120 BPM 下对应第 4 秒。用 `--offset 0.3` 将首拍放在音乐开始后 0.3 秒。末尾留四拍拉远。价格纵轴采用对数坐标，横向每个采样点等距，画面中的柱连接前后收盘价。顶部显示最近已抵达的报价，右侧为相对首点的变化。

### 音乐与高清导出

```sh
python market_cinema.py story.csv --title "海风计划" --music song.wav --bpm 104 --offset 0.3 --fx-gain 0.85 --width 1080 --fps 60 -o final.mp4
```

- 主曲从头原速播放，按片长结束，末尾短淡出。音轨过短会提示重新编排。素材需由使用者自行准备并确认使用权限。
- 默认 540 × 960、30 fps。可用宽度为 540 和 1080，帧率为 24、30 或 60。音效增益范围为 0 到 2。
- 请先自行核实数据与新闻，再按乐句取样。当前版本不联网抓行情、不推断新闻因果、不自动识别 BPM。单段最长 15 分钟，已有输出文件会保留。

</details>

<details>
<summary><b>字体与分镜复现</b></summary>

```sh
python preview.py --at 6.42 9.48 11.27 20.5 -o shots.png
```

支持 Windows 微软雅黑、macOS 苹方与 Linux Noto Sans CJK 常见安装路径。可通过 `--font` 指定本机字体。原项目已在 Windows + Python 3.10 实测。已有文件不会被覆盖，可用 `-o` 指定新文件名。

</details>

## 分层音效

如果终端显示 `Local SFX: none (synthesis only)`，说明当前使用的是合成音效，包含片尾拉远声。要在自己的视频里叠加同款采样，打开项目里的 `assets/sfx/` 目录，按下表放入已获授权的文件。两种渲染命令都会自动加载，终端的 **Local SFX** 会列出加载结果。

| 本地文件名 | Pixabay 编号 | 触发时机 |
| --- | --- | --- |
| kick.mp3 | 455285 | 上涨落点，突破时加重闷鼓 |
| fireworks.mp3 | 443169 | 轻涨一层，突破时两次绽放 |
| electric.mp3 | 386160 | 闪电击中折线 |
| thunder.mp3 | 464187 | 电击后 35 毫秒接雷声 |
| zoom.mp3 | 452953 | 片尾镜头拉远 |

支持 MP3、WAV 和 FLAC，也能识别以短横线加编号结尾的原文件名。独立导出的 WAV 仍为合成音效。示例中的录音遵循 [Pixabay 许可](https://pixabay.com/service/license-summary/)，不包含在代码的 MIT 许可中。请勿提交本地原始录音。

## 推荐歌单

第一次做连续上涨的行情，建议先试 **SLAVA FUNK!**。先听出一段完整的高潮，把几次突破依次放在重拍上，最强的一次留给最后。短暂回调时让音乐继续走，镜头跟住大趋势。

| 曲名 | 艺人 | 推荐用法 |
| --- | --- | --- |
| SLAVA FUNK! | MVSTERIOUS, Hxmr, yngastrobeatz, EVO | 连续突破，逐次加强鼓声和烟花 |
| SLOW MOTION (CASTLE. Remix) | Jonah Marais, Castle. | 长周期叙事，给开场和转折留出读标题的时间 |
| DOMAIN | CHASHKAKEFIRA, DJ PXRPLE, DJ YHR | 危机段落，先出事件标题，等价格急跌时再落雷 |
| BRODYAGA FUNK | Eternxlkz | 快速反弹，把第一波强劲回升对到重拍 |

**歌曲请自行获取并确认使用授权。** 仓库只列曲名和艺人，不提供这些歌曲的音频或下载链接。建议一条短片用一首歌，按手头版本实测 BPM 和首拍偏移。

## 项目信息

[制作方法](SSE-02.md) · [更新日志](CHANGELOG.md) · [时间轴](timeline.py) · [镜头与特效](visuals.py) · [音频与导出](market_cinema.py)

运行 `python -m unittest -v` 执行测试。欢迎提交使用反馈及可复现的问题。

<div align="center">

如果 ChartFlare 对你有帮助，欢迎为项目点亮 Star ⭐

[MIT License](LICENSE) · 首页分镜由仓库内的虚构数据生成。

</div>
