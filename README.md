<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

让金融历史拥有电影般的表现力。

[简体中文](README.md) · [English](README.en.md) · [SSE-02](SSE-02.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

![Four frames from the ChartFlare Python renderer](storyboard.png)

**ChartFlare** 把一张行情表拍成 9∶16 竖屏短片。你决定哪一拍出现新闻、哪一拍突破或下挫，镜头跟随折线移动，最后拉远看完整段历史。

上图截自虚构的「海风指数」。第 18 拍，台风逼近，风场停机。两拍多以后，价格从 79 跌到 61，闪电才落下。把新闻和价格分开编排，就能给观众留出读完标题的时间。

## 为什么选择 ChartFlare

- **事件驱动：** 新闻标题、行情变化、特效可以独立编排。
- **电影化镜头：** 跟随价格走势，结尾拉远展示全局。
- **离线生成：** 从 CSV 到竖屏 MP4，无需行情 API 密钥。

## 先体验，再安装

[下载独立 HTML 预览](https://raw.githubusercontent.com/wyf345/chartflare/main/docs/index.html)，保存为 `index.html` 后直接用浏览器打开，支持播放、暂停和拖动进度条。它演示节拍与事件关系，并非完整视频渲染器。完整 MP4 生成方式如下。

## 第一次运行

下载并解压项目，在项目目录打开终端。使用 Python 3.10 或更高版本。

```sh
python -m pip install -r requirements.txt
python preview.py
python market_cinema.py
```

| 输出 | 用途 |
| --- | --- |
| `preview.png` | 预览轻涨、突破、下挫和全景。没有特效时按时间取样 |
| `demo.mp4` | 约 20.6 秒，H.264 视频和 AAC 音频，内置合成低鼓、焰火和雷声，默认无配乐 |

安装后可离线使用，无需 API 密钥。已有文件不会被覆盖，再次运行时用 `-o` 换一个文件名。

<details>
<summary>复现首页分镜或指定字体</summary>

按秒指定四个时刻，程序会取最近的视频帧。

```sh
python preview.py --at 6.42 9.48 11.27 20.5 -o shots.png
```

支持 Windows 微软雅黑、macOS 苹方和 Linux Noto Sans CJK 常见安装路径。找不到字体时用 `--font` 指定本机字体文件。已在 Windows + Python 3.10 实测。

</details>

## 制作自己的短片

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

### 加入自己的音乐

```sh
python market_cinema.py story.csv --title "海风计划" --music song.wav --bpm 104 --offset 0.3 --fx-gain 0.85 --width 1080 --fps 60 -o final.mp4
```

- 主曲从头原速播放，按片长结束，末尾短淡出。音轨过短会提示重新编排。素材需由使用者自行准备并确认使用权限。
- 默认 540 × 960、30 fps。可用宽度为 540 和 1080，帧率为 24、30 或 60。音效增益范围为 0 到 2。
- 请先自行核实数据与新闻，再按乐句取样。当前版本不联网抓行情、不推断新闻因果、不自动识别 BPM。单段最长 15 分钟，已有输出文件会保留。

## 深入了解

- [SSE-02 制作方法](SSE-02.md) · 从事件选取到音乐与镜头验收
- [timeline.py](timeline.py) · 数据校验、节拍映射、跟随与拉远
- [visuals.py](visuals.py) · 柱线同步、局部回弹与程序化粒子
- [market_cinema.py](market_cinema.py) · 声音合成、混音与封装

运行 `python -m unittest -v` 检查时间轴、异常输入、音轨长度和视频导出。欢迎提交可复现的问题，建议使用虚构的最小 CSV 示例。

[MIT License](LICENSE) · 首页分镜由本仓库的模拟数据和渲染器生成。

