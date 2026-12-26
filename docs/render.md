# 这场戏值得用本地渲染器吗

**重建金线样片**　在仓库根目录按[环境说明](../docs/render.md)安装依赖，运行 `python reference/render.py -o my-nasdaq.mp4`。画面应有 5,048.62 点水平线。默认效果音为合成替代，原录音未入库。通用预览默认按特效选帧，不能复现专用金线。查看样片节点请用 [四帧图](../reference/frames.jpg)。分镜模式未提供音乐和音效时可能静音。中文缺字时用 `--font` 指定可用的中文字体。

[首页](../README.md) · [English](render.en.md) · [选镜清单](expressions.md) · [分镜字段](tracks.md)

先写明切镜后必须保留什么。若通用轨道无法表现受力、回望等细节，可以自写镜头。以下只针对仓库自带工具。

## 先隔离环境问题

打开 [样片的选点表](../reference/nasdaq.csv) 看哪里加速、哪里停留。再读 [样片脚本](../reference/render.py) 里的 CARDS 和 RecordLine，前者编排屏幕文字，后者让旧高一直留在画面上。修改样片文案要改 CARDS。给新题材做片时，让 AI 在 `projects/片名/` 编写自己的文件。不要在原表上直接替换指数名称。

使用 Python 3.10 或更新版本，从项目根目录运行。中文系统通常可以自动找到字体。需要时加 `--font` 指向本地中文字体文件。下面的命令各有用途，可单独运行。

```sh
python -m pip install -r renderer/requirements.txt
python reference/render.py -o my-nasdaq.mp4
```

## 只有自己的工程准备好后才继续

- UTF-8 CSV 必填 `date,close,beat`。日期用 YYYY-MM-DD，同日多笔另填 `time`，统一时区。可选 `low,high,chapter,event,detail,effect`。首行第 0 拍、无特效。后续时间和拍号严格递增。上涨可填 `lift` 或 `burst`，下跌填 `strike`。没有证据的因果关系不要用字幕暗示。
- `--offset` 为成片首拍偏移秒数，`--music-start` 为音源裁入秒数，`--music-gain` 控制配乐增益。音源须够长。分镜模式不自动补录音或配乐。通用模式省略 `--scene` 时会调用合成效果，并可叠加本地录音。
- `--inspect` 适用于分镜模式。它可以检查素材、时长和落点，无法判断史料与叙事。实际试看片头、主击、结尾。

以下路径、拍速和时刻是示范值。先查输入，再看关键帧，最后输出。若预览方向有误，先查[轨道](tracks.md)，不要靠混音补救。

下列三条假定你已经创建了相应素材和至少 9 秒的分镜。预览时间以秒计。默认正值对数轴，线性坐标或包含零、负数时，预览、检查、成片都加 `--linear`。使用序幕时三个命令都加 `--opening projects/cut/opening.json`。调整节奏优先修改拍位，保持原价和日期。通用渲染器不会自动添加样片特有的旧高线。

```sh
python renderer/market_cinema.py projects/cut/story.csv --scene projects/cut/scene.json --bpm 108 --inspect
python renderer/preview.py projects/cut/story.csv --title "片名" --bpm 108 --scene projects/cut/scene.json --at 1 3 6 9 -o projects/cut/frames.png
python renderer/market_cinema.py projects/cut/story.csv --title "片名" --scene projects/cut/scene.json --music projects/cut/song.wav --sfx-dir projects/cut/sfx --bpm 108 --fps 60 --width 1080 -o projects/cut/film.mp4
```

## 声音与使用范围

[样片](../reference/README.md) 使用内置 Tideglass 配乐。默认重建以合成效果代替录音。希望用自己的录音时，给样片脚本或分镜渲染命令加 `--sfx-dir 目录`。分镜录音按用途匹配，文件名为 kick、fireworks、electric、thunder、zoom，分别用于鼓、烟花、放电、雷声和回卷。支持 WAV、FLAC、MP3、M4A。同一用途只留一份。
可按 [Pixabay](https://pixabay.com/sound-effects/) 编号查找素材。闷鼓 455285、烟花 443169、放电 386160、雷声 464187、回卷 452953。参阅[使用许可](https://pixabay.com/service/license-summary/)。请保留自己的素材来源和授权记录。
选曲参考只列名称。连续主升可试 SLAVA FUNK!，长叙事可试 SLOW MOTION (CASTLE. Remix)，突发危机可试 DOMAIN，快速反弹可试 BRODYAGA FUNK。按你拿到的版本实测鼓点。

## 旧版迁移

Python 文件和依赖清单移入 `renderer/`，分镜说明移入 `docs/`。单独下载旧版请看[历史版本](https://github.com/wyf345/chartflare/releases)。无需为新的片子运行旧版示例。开发者可运行 `python -m unittest discover -s renderer/tests`，在此之前将 renderer 加入 PYTHONPATH，或直接进入 renderer 目录运行 `python -m unittest discover -s tests`。