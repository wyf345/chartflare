# 如果把金线拿走，还看得出等了多久吗？

**重建金线样片**　在仓库根目录按[环境说明](../docs/render.md)安装依赖，运行 `python reference/render.py -o my-nasdaq.mp4`。画面应有 5,048.62 点水平线。默认效果音为合成替代，原录音未入库。通用预览默认按特效选帧，不能复现专用金线。查看样片节点请用 [四帧图](../reference/frames.jpg)。分镜模式未提供音乐和音效时可能静音。中文缺字时用 `--font` 指定可用的中文字体。

[视觉教学案例库 · 视频、关键帧、纯文字](CASES.md)

第一次阅读可以只看文字。波兰球指用旗帜图案、眼神和位移表演的球形角色。行情端点指曲线上最新显示的报价，旧高线标记此前的高值。

[看有声参考片](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4) · [收盘选点](nasdaq.csv) · [本片镜头代码](render.py) · [返回首页](../README.md)

![同一条旧高线贯穿泡沫顶点、两次下跌和新高](frames.jpg)

**创作问题**　如果你在互联网泡沫顶峰记下纳斯达克综合指数，需要等多久，才能再看到更高的收盘点位？

先试只显示日期和移动中的指数。到第二次反弹，观众还得记住多年前的数字。把当年的收盘高度留在同一坐标里，读数就变成看距离。金色只是为了和行情分开。换成其他清楚的记号也能工作。

## 带着问题重看

| 片中位置 | 故事动作 | 本片如何保留线索 |
| --- | --- | --- |
| 0–2.2 秒 | 先让指数冲上去 | 让观众看见那条线是怎样形成的。到达旧高再画线 |
| 2.2–7.2 秒 | 5,048.62 点跌到 1,114.11 点 | 让下跌占满竖向空间。金线留在原处，别追着跌幅缩放 |
| 7.2–12.8 秒 | 第一次复苏，再遇金融危机 | 保留旧高。让观众自己发现反弹离它还远 |
| 12.8–18.3 秒 | 重新接近，最后差 13.45 点 | 压缩平静年份，给最后一小段距离留出时间 |
| 18.3 秒至片尾 | 收在 5,056.06 点 | 把爆发留给刷新纪录的一刻。用“15 年”回答片头 |

## 什么情况下要重做

若改问盘中何时越线，收盘样本无法给出答案。若改问买入者的实际收益，还要先确定投资工具、分红和费用。若问整段跌得多深，另核区间低点，避免从选点表推断全部极值。

## 数据和素材
- [Nasdaq Composite · NASDAQCOM](https://fred.stlouisfed.org/series/NASDAQCOM)，来源为 Nasdaq，经 FRED 提供。选取 1999-01-04 至 2015-04-23 的 35 个交易日，使用美国交易日收盘点位。横向距离按剪辑节奏压缩，折线只连接选点。代码列 `beat` 是放映时刻。指数收盘纪录不等于含分红或经通胀调整的投资回报。
- [Reuters，2015-04-23](https://finance.yahoo.com/news/us-stocks-nasdaq-sets-closing-204648766.html) 对照前后两次纪录和谷底。4 月 22 日收盘 5,035.17，离旧高差 13.45 点。最后两次收盘在图上非常接近，字幕补足肉眼分不出的差距。
- 样片用仓库内的 Tideglass 配乐和本地电击、雷声、鼓与烟花录音混音。[音效清单及来源](../docs/render.md)。不附原始录音。代码的 MIT 许可不覆盖第三方行情和音频。另作发布前请核对相应使用范围。
- [渲染说明](../docs/render.md) 中有命令。默认复现使用内置配乐及合成音效，本地传入相应录音后才有样片的录音层。样片为便于下载压缩至 540 × 960、30 fps。

## English · Remove the line

Look away during the early peak. Can you still compare the later rebound with that close? The line carries a memory across cuts. A question about intraday records would require different evidence.

**Watch the gold line.** The Nasdaq Composite closed at 5,048.62 on March 10, 2000. The line stays fixed through the dot-com crash, the recovery and the financial crisis. On April 22, 2015, the close was still 13.45 points short. The next day it reached 5,056.06. The final caption answers the opening question.

The film uses 35 selected closes from Nasdaq via FRED. Horizontal spacing follows the edit. The level is a nominal index close, not a total return. See the sources above and [English rendering notes](../docs/render.en.md). The example uses the bundled score and local recordings. Source recordings are excluded.