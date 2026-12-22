<div align="center">

<img src="docs/chartflare.svg" alt="ChartFlare" width="280">

**把金融历史拍成一部有节奏的短片**

[English](README.en.md) · [下载到电脑](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [给 AI 的制作说明](AGENTS.md) · [表达方式清单](docs/expressions.md)

</div>

ChartFlare 是一套面向 AI 的开源金融影像创作方法与制作标准。先从故事里选出主演，再为它设计舞台。曲线、角色、地图、实物都可以独立撑起一部短片。

## 从这里开始

**[阅读完整手册](ChartFlare.md) · [复制全文给聊天助手](https://raw.githubusercontent.com/wyf345/chartflare/main/ChartFlare.md)**

只用聊天助手，上传 ChartFlare.md 或粘贴全文。能操作本地工程的助手先读 [AGENTS.md](AGENTS.md)。把下面的片名换成你的题材。

> 请为《____》试两种拍法。先说普通观众最难理解哪一步，给同一场戏选两位不同的主演，分别说明画风、关键动作和可能的误读。推荐一种，写出最难拍的连续三镜，标注景别、运镜、声音、事实来源与待核项。按我的授权范围推进。

|现在卡在哪里？|去哪里找|
|---|---|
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
