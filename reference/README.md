# 一条金线，十五年

[看有声参考片](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4) · [收盘选点](nasdaq.csv) · [本片镜头代码](render.py) · [返回首页](../README.md)

![同一条旧高线贯穿泡沫顶点、两次下跌和新高](frames.jpg)

**创作问题**　如果你在互联网泡沫顶峰记下纳斯达克综合指数，需要等多久，才能再看到更高的收盘点位？

| 片中位置 | 故事动作 | 给 AI 的镜头指令 |
| --- | --- | --- |
| 0–2.2 秒 | 先让指数冲上去 | 让观众看见那条线是怎样形成的。到达旧高再画线 |
| 2.2–7.2 秒 | 5,048.62 点跌到 1,114.11 点 | 让下跌占满竖向空间。金线留在原处，别追着跌幅缩放 |
| 7.2–12.8 秒 | 第一次复苏，再遇金融危机 | 保留旧高。让观众自己发现反弹离它还远 |
| 12.8–18.3 秒 | 重新接近，最后差 13.45 点 | 压缩平静年份，给最后一小段距离留出时间 |
| 18.3 秒至片尾 | 收在 5,056.06 点 | 把爆发留给刷新纪录的一刻。用“15 年”回答片头 |

选择一条固定的金线，是因为观众要比较的是两个相隔多年的收盘价。这里没有必要安排国家球、通话或双线。换成谈判题材，先看[表达方式清单](../docs/expressions.md)。

## 数据和素材

- [Nasdaq Composite · NASDAQCOM](https://fred.stlouisfed.org/series/NASDAQCOM)，来源为 Nasdaq，经 FRED 提供。选取 1999-01-04 至 2015-04-23 的 35 个交易日，使用美国交易日收盘点位。横向距离按剪辑节奏压缩，折线只连接选点。代码列 `beat` 是放映时刻。指数收盘纪录不等于含分红或经通胀调整的投资回报。
- [Reuters，2015-04-23](https://finance.yahoo.com/news/us-stocks-nasdaq-sets-closing-204648766.html) 对照前后两次纪录和谷底。4 月 22 日收盘 5,035.17，离旧高差 13.45 点。最后两次收盘在图上非常接近，字幕补足肉眼分不出的差距。
- 样片用仓库内的 Tideglass 配乐和本地电击、雷声、鼓与烟花录音混音。[音效清单及来源](../docs/render.md)。不附原始录音。代码的 MIT 许可不覆盖第三方行情和音频。另作发布前请核对相应使用范围。
- [渲染说明](../docs/render.md) 中有命令。默认复现使用内置配乐及合成音效，本地传入相应录音后才有样片的录音层。样片为便于下载压缩至 540 × 960、30 fps。

## English · A record that stood for 15 years

**Watch the gold line.** The Nasdaq Composite closed at 5,048.62 on March 10, 2000. The line stays fixed through the dot-com crash, the recovery and the financial crisis. On April 22, 2015, the close was still 13.45 points short. The next day it reached 5,056.06. The final caption answers the opening question.

The film uses 35 selected closes from Nasdaq via FRED. Horizontal spacing follows the edit. The level is a nominal index close, not a total return. See the sources above and [English rendering notes](../docs/render.en.md). The example uses the bundled score and local recordings. Source recordings are excluded.
