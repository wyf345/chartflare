# 用分镜轨道控制画面

[English](SCENES.en.md) · [快速开始](README.md)

[行情表](examples/island.csv) 决定价格何时抵达，[序幕](examples/island.json) 决定镜头何时回卷，[分镜](examples/island.scene.json) 决定观众能看多久。试着只把工厂停产的主标题从第 13.5 拍提前到第 13 拍。买方和价格都按原节奏走，观众能提前半拍看到新闻。

## 先看四个关键画面

按快速开始安装依赖，在项目根目录运行以下命令。

```sh
python market_cinema.py examples/island.csv --linear --opening examples/island.json --scene examples/island.scene.json --bpm 108 --inspect
python preview.py examples/island.csv --linear --opening examples/island.json --scene examples/island.scene.json --bpm 108 --at 3.17 10 14 19.9 -o island.shots.png
python cinema_demo.py --scene
```

第一条只输出时长、落点、录音触发数和警告。第二条按秒截取四帧。第三条用内置配乐渲染虚构示例。重复渲染前请移走已有成片，或用 `-o` 换一个输出文件名。

## 怎么排拍子

分镜 JSON 的 `version` 为 1。每条轨道按拍号递增写入 `[拍号, 内容]`，内容持续到下一次变化，用 `null` 清空。第 0 拍是整支片子的首拍，出现时间为 `offset + 拍号 × 60 / bpm` 秒。序幕 6 拍，倒回 3 拍，正文第 3 行数据落在全片第 9 拍。108 BPM、零偏移时正好是第 5 秒。

- `title` 和 `detail` 分别接管标题和说明，最多 34 字和 60 字。省略哪条轨道，哪一行就继续用 CSV 的文字。
- 在 `actors` 中给每一方填写 `name`，可加分镜目录下的本地图标 `icon`。左右两侧用 `left` 和 `right` 引用 ID。双方保持不动时，可以只改中间的 `relation`。
- `places` 用经度、纬度的顺序标点。地图轨道 `map` 用 `["island"]` 聚焦海岛，用 `["island","grid"]` 连线，加第三项 `"break"` 表达中断。[离线底图](assets/COAST.md) 只画海岸线。
- 可选的 `comparison` 用 `start` 和 `end` 指定起止拍号，`name` 标注对照系列，`points` 至少写两组按行号递增的 `[数据行号, 价格]`。去掉表头从 0 计数，对照开始时须已走完这些行。用 `focus` 选取其中一行，`primary` 标注主系列。示例第 13 行的两地报价为 −22 和 34，单位一致，价差为 56。含零或负价时加 `--linear`。
- 同日多笔报价，在该日每行的 `time` 列填写严格递增的时间，如 `09:30` 和 `09:30:01`。导入前统一时区。

## 换成自己的音乐和录音

请使用获准发布的素材，把下面的文件路径、速度和起播时间换成自己的。可以先把 `-o cut.mp4` 换成 `--inspect` 检查素材。

```sh
python market_cinema.py examples/island.csv --linear --opening examples/island.json --scene examples/island.scene.json --bpm 108 --music song.wav --music-start 12.5 --music-gain 0.43 --sfx-dir assets/sfx -o cut.mp4
```

音乐从文件的第 12.5 秒开始原速播放，剩余长度要够整片使用。直接运行 `market_cinema.py --scene` 时需要明确提供配乐和录音。只要音乐就去掉 `--sfx-dir`，引擎不会自动补合成音效。发行页的两支视频沿用了 v1.0.0 已公开的混音。

[录音目录](README.md#分层音效) 支持 WAV、FLAC、MP3 和 M4A。上涨用 `kick`，突破再加 `fireworks`，下跌用 `electric` 和 `thunder`，倒回用 `zoom`，落地接 `kick`。每种需要的声音只能匹配一个文件，缺失或重复都会报错。