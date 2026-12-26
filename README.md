<div align="center">

<img src="docs/chartflare.svg" alt="ChartFlare" width="280">

**和 AI 一起把金融历史拍成短片**

[English](README.en.md) · [下载主分支](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [第一次使用](START_HERE.md)

</div>

ChartFlare 提供一套跨工具的创作方法。先找出观众最容易看错的地方，再决定怎么拍。

**[第一次使用，跟着一个问题走到 MP4](START_HERE.md)**　只给题材，先看一幕怎么讲。委托完整制作，助手在可执行环境里继续做到可播放初稿。只能聊天时，带走脚本和运行步骤。

|我想做什么|打开这里|能得到什么|
|---|---|---|
|让 AI 帮我设计新片|[单文件导演手册](ChartFlare.md) · [工作指令](AGENTS.md)|从史实推导分镜，可用自己的工具制作|
|看别人怎么做|[香港篇完整过程](reference/HONG-KONG.md) · [案例库](reference/CASES.md)|看片段、读取舍、下载[填好的分镜表](docs/shot-list-hk.csv)|
|在本地跑示例|[纳指重建步骤](docs/render.md) · [可选渲染器](renderer/)|用专用脚本重建纳指画面，通用工具可制作行情动画|

## 香港篇 · 一场戏怎么设计

**下图取自定制动画。** 仓库提供静音片段、关键帧和文字教学。船、风暴、盾牌、后滑与回望等镜头需要单独制作，仓库未包含香港篇的生成代码。

[![卖单撞向港元盾，脚下支撑倾斜，身后出现支援，随后收市](reference/close-frames.jpg)](reference/HONG-KONG.md)

[读完整过程](reference/HONG-KONG.md) · [选镜方法](docs/expressions.md) · [零上下文原则](ChartFlare.md#最高编写规范--零上下文原则)

## 试一个自己的题材

**[第一次使用](START_HERE.md) · [单文件导演手册](ChartFlare.md) · [复制全文](https://raw.githubusercontent.com/wyf345/chartflare/main/ChartFlare.md)**

> 我想给【观众】讲《____》。按照手册，先找出这件事里最值得看见、又最容易看错的地方。用有依据的画面让我看懂它，再从这里展开。已有方向和素材请沿用。

## 看一次选择是怎样产生的

[![点击播放。四帧来自同一支短片，分别是旧高、谷底、金融危机和新纪录](reference/frames.jpg)](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4)

[播放纳指样片](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4) · [拆解每次取舍](reference/README.md)

观众要知道一条纪录维持多久，必须记得多年前的高度。于是金线留在原处。若想知道持有期间最难熬的时刻，标记历史高值的水平线能回答多少？带着这个问题看一遍。

## 从你卡住的地方进入

|问题|去哪里|
|---|---|
|遇到全新题材，怎样从零开始？|[从事实到试拍](ChartFlare.md)|
|画面很忙却看不懂？|[从误读推导表达](docs/expressions.md)|
|行情给人的感觉对吗？|[比较与时间](docs/SSE-03.md)|
|怎样把想法交给下一人？|[分镜工作表](docs/shot-list.csv)|
|需要本地出片？|[判断工具是否适用](docs/render.md) · [源码](renderer/)|

[变更记录](CHANGELOG.md) · [MIT](LICENSE)