<div align="center">

<img src="docs/chartflare.svg" alt="ChartFlare" width="280">

**把金融历史拍成一部有节奏的短片**

[English](README.en.md) · [下载到电脑](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [给 AI 的制作说明](AGENTS.md) · [表达方式清单](docs/expressions.md)

</div>

ChartFlare 是一套面向 AI 的开源金融影像创作方法与制作标准。从观众需要分清的事情出发，找出证据，再决定怎样拍。

## 从这里开始

[先读推导方法](ChartFlare.md#从事实到镜头) · [看一个从零设计的例子](ChartFlare.md#一次从零开始的练习)

一家公司多卖了 20 件，另一家只多卖了 5 件。为什么后者的增幅可能更大？手册用这个问题示范如何从比较的条件推导出构图，以及何时该放弃这套拍法。

**[阅读完整手册](ChartFlare.md) · [复制全文给聊天助手](https://raw.githubusercontent.com/wyf345/chartflare/main/ChartFlare.md)**

只用聊天助手，上传 ChartFlare.md 或粘贴全文。能操作本地工程的助手先读 [AGENTS.md](AGENTS.md)。把下面的片名换成你的题材。

> 按 ChartFlare 为【观众】制作《____》。先明确观众看完该理解或感受到什么，找出能支撑它的事实和画面线索。用最简单的画面试拍或描述关键一幕，说明什么情况下这拍法会误导，再据此安排前后镜头。遵循已有创作决定和授权范围。

|现在卡在哪里？|去哪里找|
|---|---|
|第一次接触新题材，怎么推导？|[从事实到镜头](ChartFlare.md#从事实到镜头)|
|这期跟着谁看？|[01 创作纲领](ChartFlare.md#01-创作纲领)|
|曲线、波兰球、地图和声音怎么搭？|[02 表达元素](ChartFlare.md#02-表达元素)|
|画面该是什么样？|[03 美术方向](ChartFlare.md#03-美术方向)|
|抽象机制怎么演？|[04 金融概念怎样变成动作](ChartFlare.md#04-金融概念怎样变成动作)|
|要拍多近，镜头往哪儿走？|[05 景别与运镜](ChartFlare.md#05-景别与运镜)|
|动作怎么接，情绪怎么延续？|[06 角色表演与情绪](ChartFlare.md#06-角色表演与情绪)|
|怎么从选题做到交片？|[07 制作流程与验收](ChartFlare.md#07-制作流程与验收)|
|初稿看不懂，该改哪一镜？|[08 案例教学](ChartFlare.md#08-案例教学)|
|换模型或电脑要带走什么？|[09 可选实现与换机交接](ChartFlare.md#09-可选实现与换机交接)|

[分镜模板](docs/shot-list.csv) · [选镜与代码示例](docs/expressions.md) · [行情专项标准](docs/SSE-03.md) · [可选渲染器](docs/render.md)

## 参考案例 · 纳指重返旧高用了多久？

2000 年 3 月 10 日，纳斯达克综合指数收在 **5,048.62 点**。把画面里的金线留在这里。互联网泡沫破裂，市场反弹，又遇上金融危机。直到 2015 年 4 月 23 日，收盘价才第一次越过它。

[![点击播放。四帧来自同一支短片，分别是旧高、谷底、金融危机和新纪录](reference/frames.jpg)](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4)

**[播放或下载有声参考片 · 21 秒](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4)**　·　[看这支片怎么编排](reference/README.md)　·　[行情选点](reference/nasdaq.csv)

只盯着那条线看一遍，你就知道哪一次反弹还差得远。换个题材，最值得保留的也许是一张被退回的协议、一条被切断的航线，或者刚被跌穿的零线。

[更新记录](CHANGELOG.md) · [MIT 许可](LICENSE)
