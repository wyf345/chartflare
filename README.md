<div align="center">

<img src="docs/chartflare.svg" alt="ChartFlare" width="280">

**把金融历史拍成一部有节奏的短片**

[English](README.en.md) · [下载到电脑](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [给 AI 的制作说明](AGENTS.md) · [表达方式清单](docs/expressions.md)

</div>

ChartFlare 是一套面向 AI 的开源金融影像创作方法与制作标准。先从故事里选出主演，再为它设计舞台。曲线、角色、地图、实物都可以独立撑起一部短片。

## 从这里开始

**[打开单文件制作手册](ChartFlare.md) · [下载用的纯文本](https://raw.githubusercontent.com/wyf345/chartflare/main/ChartFlare.md)**

- 用聊天助手时，上传这一个文件或粘贴全文。没有运行工具也可以先拿到分镜、素材清单和制作步骤。
- 用能操作本地文件的助手时，解压项目，让它先读 [AGENTS.md](AGENTS.md)。已有软件可以继续用，仓库里的渲染器可选。
- 直接复制下面这句话，把题材换掉即可。

> 请按本手册为不懂金融的观众制作《____》。先给出开场问题、史料依据、主演选择、最难拍的一场戏和分镜。说明你能实际完成哪些步骤。按我指定的范围推进，交接时留下下一位制作者能继续使用的文件。

|模块|入口|
|---|---|
|[01 创作纲领](ChartFlare.md#01-创作纲领)|目标和史实边界|
|[02 导演手册](ChartFlare.md#02-导演手册)|选角、表演、运镜与情绪|
|[03 表达方式库](ChartFlare.md#03-表达方式库)|[更多选镜方法](docs/expressions.md)|
|[04 制作流程与验收](ChartFlare.md#04-制作流程与验收)|[分镜模板](docs/shot-list.csv) · [行情片细则](docs/SSE-03.md)|
|[05 案例教学](ChartFlare.md#05-案例教学)|香港、负油价、黄金与[纳指样片](reference/README.md)|
|[06 可选实现与换机交接](ChartFlare.md#06-可选实现与换机交接)|[本地说明](docs/render.md) · [参考代码](renderer/)|

## 参考案例 · 纳指重返旧高用了多久？

2000 年 3 月 10 日，纳斯达克综合指数收在 **5,048.62 点**。把画面里的金线留在这里。互联网泡沫破裂，市场反弹，又遇上金融危机。直到 2015 年 4 月 23 日，收盘价才第一次越过它。

[![点击播放。四帧来自同一支短片，分别是旧高、谷底、金融危机和新纪录](reference/frames.jpg)](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4)

**[播放或下载有声参考片 · 21 秒](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/nasdaq.mp4)**　·　[看这支片怎么编排](reference/README.md)　·　[行情选点](reference/nasdaq.csv)

只盯着那条线看一遍，你就知道哪一次反弹还差得远。换个题材，最值得保留的也许是一张被退回的协议、一条被切断的航线，或者刚被跌穿的零线。

## 表达方式清单

先找出观众最难看懂的地方，再挑能解决它的镜头。**一支片可以只用其中两三种。**

| 想让观众看懂什么 | 可以怎么拍 |
| --- | --- |
| 一个反常的结果 | **生活化开场**　加油机亮满，出钞口却吐出钞票。把假设说清楚，再切到真实市场 |
| 谁在拒绝谁 | **波兰球 / 国家球表演**　眯眼、转身、退回提案。给角色一次完整的反应时间 |
| 谁联系了谁 | **三角构图与分岔声波**　斡旋者在上，双方在下。谈妥后原位亮勾 |
| 冲突波及哪里 | **世界地图**　连线、断线、分岔，同步交代地理关系 |
| 为什么看似结束又出了事 | **假结局与反应转场**　让观众看清协议生效条件，角色一眨眼，行情继续走 |
| 事情怎样走到这一步 | **先放结果，再沿曲线倒回**　镜头回到矛盾出现的那天 |
| 这波上涨有多猛 | **主升浪接力**　柱体和端点先冲，闷鼓落下，金光和烟花随后展开 |
| 下跌有多深 | **连续雷击与固定参照线**　保持零线或旧高可见，每一击都拉大距离 |
| 两个市场差在哪里 | **同日双线**　统一单位、日期和比例，在同一处标出差距 |
| 哪几个字一定要留 | **短标签**　用“减产”“拒签”“倒贴”补足动作，报价和日期留在固定位置 |

[打开完整清单，查看适用条件、常见误读和实现入口 →](docs/expressions.md)

## 该打开哪个文件？

| 你要做的事 | 入口 |
| --- | --- |
| 指挥 AI 做片 | [AGENTS.md](AGENTS.md) |
| 看真实案例和代码 | [reference/](reference/) |
| 选表达方式、读制作标准 | [选镜清单](docs/expressions.md) · [SSE-03](docs/SSE-03.md) |
| 交给 AI 配置音乐、分镜和导出 | [本地渲染说明](docs/render.md) · [渲染器源码](renderer/) |

[更新记录](CHANGELOG.md) · [MIT 许可](LICENSE) · [English](README.en.md)
