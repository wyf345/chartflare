<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

让金融历史拥有电影般的表现力。

[简体中文](README.md) · [English](README.en.md) · [SSE-02](SSE-02.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

![Four frames from the ChartFlare Python renderer](storyboard.png)

## 让数据成为故事

ChartFlare 是一款开源金融动画生成工具。将行情、重大事件和音乐节拍编排在同一条时间轴上，生成具有电影感的竖屏视频。

不只是展示涨跌，更是讲述涨跌背后的故事。

| 叙事 | 镜头 | 节奏 |
| :--- | :--- | :--- |
| 让关键事件在恰当的时刻出现 | 跟随行情走势，最终拉远呈现全局 | 将突破、下跌与视觉特效、音效编排在节拍上 |

## 从数据到成片

**CSV 行情表 → 事件与节拍 → 动画渲染 → MP4 视频**

上方分镜来自虚构的海上风电指数：台风预警先出现，随后行情下跌、闪电落下。新闻与价格变化可以分别安排，为观众留出理解故事的时间。

[体验动态预览（下载 HTML）](https://raw.githubusercontent.com/wyf345/chartflare/main/docs/index.html) · [查看示例数据](example.csv)

> 将 HTML 保存到本地后，用浏览器打开即可播放、暂停或拖动进度。预览带成片混音，完整镜头运动与粒子特效请看 Python 导出的视频。

## 快速开始

需要 Python 3.10+。下载并解压项目，在项目目录打开终端，运行：

```sh
python -m pip install -r requirements.txt
python preview.py
python market_cinema.py
```

生成两个文件：

| 文件 | 内容 |
| --- | --- |
| `preview.png` | 四帧关键画面，快速检查分镜 |
| `demo.mp4` | 约 20.6 秒的竖屏动画，内置合成音效 |

安装完成后即可离线运行，无需 API 密钥。

## 一键生成素材包

安装依赖后运行 `python starter.py`。每次都会新建一个 `chartflare-*` 文件夹，包含带配乐的海风指数短片 `film.mp4` 和四个可单独使用的 WAV 文件。只想试听时运行 `python starter.py --audio-only`。

| 文件 | 适合的画面 |
| --- | --- |
| Tideglass.wav | 108 BPM 连续电子配乐，第 18 拍收掉节奏，第 33 拍进入尾声 |
| lift.wav | 短促低鼓和小范围火花 |
| burst.wav | 突破时的重鼓和多次焰火爆响 |
| strike.wav | 闪电落下时的冲击和低频余响 |

在 CSV 的 `effect` 列填入对应文件名去掉扩展名的部分，就能同时触发内置画面和声音。音效会随节点略有变化。所有声音均由[代码](starter.py)在本地合成。

**用真实指数试做**　从 [FRED 下载纳斯达克综合指数 CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM)，放到项目目录，运行 `python starter.py --nasdaq NASDAQCOM.csv`。也可以指定已有文件路径。

程序按交易日序号等距选取最多 45 个收盘价，压缩到 33 拍。它只标注幅度至少 2.5% 的较大区间变化，可能漏掉区间内的高低点。生成的 `sampled.csv` 留空新闻栏，方便你核实事件后自行补充。发布前请查看 [NASDAQCOM 来源与使用说明](https://fred.stlouisfed.org/series/NASDAQCOM)。仓库不附带第三方行情文件。

## 制作自己的作品

复制 [example.csv](example.csv) 为 `story.csv`，填入自己的行情、事件与节拍，随后运行：

```sh
python market_cinema.py story.csv --title "我的市场故事" -o story.mp4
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

下载上方 HTML，点 **Play** 就能听到《Tideglass》和五层实录音效的成片混音。未使用推荐歌单中的歌曲。Python 默认离线合成音效，包括片尾拉远声。要在自己的视频里叠加同款采样，在项目根目录新建 `assets/sfx/`，按下表放入已获授权的文件。两种渲染命令都会自动加载，终端的 **Local SFX** 会列出加载结果。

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
