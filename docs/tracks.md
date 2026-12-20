# 分镜配置速查

[本地渲染](render.md) · [选镜清单](expressions.md)

分镜 JSON 版本为 1。轨道是按拍号递增的 [拍号, 内容] 列表，内容持续到下一次变化，用 null 清空。从成片第 0 拍数起，时间为 offset + 拍号 × 60 / BPM 秒，包含序幕。下面的三方协调片段可直接交给 AI 改。拍号、身份、地点都要按当期史实填写。

```json
{
  "version": 1,
  "actors": {
    "west": {
      "name": "A",
      "bands": [
        "#3e8de6",
        "#fffcee"
      ]
    },
    "east": {
      "name": "B",
      "bands": [
        "#f5dc68",
        "#973145"
      ]
    },
    "grid": {
      "name": "C"
    }
  },
  "places": {
    "west": [
      -25,
      34
    ],
    "east": [
      24,
      36
    ],
    "grid": [
      0,
      52
    ]
  },
  "tracks": {
    "stage": [
      [
        0,
        {
          "action": "call",
          "cast": [
            "west",
            "east",
            "grid"
          ],
          "label": "协调"
        }
      ],
      [
        4,
        {
          "action": "agree",
          "cast": [
            "west",
            "east",
            "grid"
          ],
          "label": "达成协议"
        }
      ],
      [
        7,
        null
      ]
    ],
    "map": [
      [
        0,
        [
          "grid",
          "west",
          "east",
          "fork"
        ]
      ],
      [
        4,
        [
          "west",
          "east"
        ]
      ],
      [
        7,
        null
      ]
    ]
  }
}
```

- `title` 和 `detail` 分别接管标题和说明，最多 34 字和 60 字。省略哪条轨道，哪一行就继续用 CSV 的文字。
- 在 `actors` 中给每一方填写 `name`，可加分镜目录下的本地图标 `icon`。左右两侧用 `left` 和 `right` 引用 ID。双方保持不动时，可以只改中间的 `relation`。
- `places` 用经度、纬度的顺序标点。地图轨道 `map` 用 `["a"]` 聚焦A 地，用 `["a","b"]` 连线，加第三项 `"break"` 表达中断。[离线底图](../renderer/assets/COAST.md) 只画海岸线。
- 可选的 `comparison` 用 `start` 和 `end` 指定起止拍号，`name` 标注对照系列，`points` 至少写两组按行号递增的 `[数据行号, 价格]`。去掉表头从 0 计数，对照开始时须已走完这些行。用 `focus` 选取其中一行，`primary` 标注主系列。含零或负价时加 `--linear`。
- 同日多笔报价，在该日每行的 `time` 列填写严格递增的时间，如 `09:30` 和 `09:30:01`。导入前统一时区。
- `tracks.stage` 沿用 `[拍号, 内容]`。内容为 `{"action":"call","cast":["west","east","grid"],"label":"电网协调"}`。该轨道在正文接管下方信息区，写 `null` 交还给原有轨道。序幕回卷期间使用原序幕。动作占用到下一个键，拉开拍距即可留出阅读时间。
- `fill / cash / ask` 不需要角色。`offer / refuse` 按左右填两位。`call / agree` 按左、右、上填三位，保持顺序。`blink / shock` 填一位。角色用 `actors` 声明名称和 1–5 个十六进制色带 `bands`，也可用本地 `icon` 作球面。球面采用原创图形，表情和波形是戏剧化示意。
- `tracks.map` 中的 `["grid","west","east","fork"]` 按源点、两端排列。这里填 `places` 的 ID。地图和角色分别定时，线条只表示联系。
- 顶层 `"runs":[{"row":9,"beats":[24,25,26,27,28,29]}]` 把第 8 行至第 9 行的运动分配到六个重拍。行号从 0 起，拍号含序幕。至少两拍，严格递增，留在相邻报价之间。按帧取整后两端各留两帧，内部至少隔 0.12 秒且不少于四帧。平价段不可用。上升时逐次抬升，目标行是 `burst` 时末击绽放。下跌触发雷击，录音尾部在下一击前收短。原到达特效由这组动作接替。报价只在到达时更新，分拍不增加交易日、成交价或成交次数。
- 顶层 `"zero":{"start":22.5,"end":32}` 只用于 `--linear`。取区间内端点与零的共同范围，固定比例，前后各留最多 0.6 拍过渡。避开对照曲线镜头。需要保留极端影线时先检查取景。省略配置恢复自动跟随。
- `--inspect` 输出 `run_rows`、`hits` 和 `zero_beat_range_y540`，后者依次为起拍、止拍、按 540 宽画面计算的零线纵坐标。它们用于定位，听感由成片判断。

倒叙用独立 JSON 传给 --opening。行号从 0 开始，land ≤ start < end。beats 是序幕拍数，rewind 是回卷拍数，各为 1–128 拍。hook 写问题，back 写返回日期。

```json
{"start": 3, "end": 6, "land": 1, "beats": 6, "rewind": 3, "hook": "How did we get here?", "back": "1999"}
```
