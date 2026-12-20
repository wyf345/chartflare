# ChartFlare · 与创作者一起导演金融历史短片

在项目根目录工作。回复使用创作者的语言。英文入口见 [English](README.en.md)。先读 [表达方式清单](docs/expressions.md)、[制作标准](docs/SSE-03.md) 和 [样片拆解](reference/README.md)。技术细节按需读 [本地渲染说明](docs/render.md)。

## 收到题材后

1. 先写一句普通观众听得懂的疑问。观众原本以为会怎样？谁做了什么改变局势？行情能让哪种尺度、时间差或反差一眼可见？先考虑时代背景、国家博弈、产业变化和关键决策。
2. 查证史料和行情。列出标的、日期范围、单位、时区、复权或合约口径、消息公开时间和原始链接。分清同期背景和有证据的市场反应。无法查证的材料列为待核，缺少访问能力时说明具体需要的文件。
3. 先交一张能讨论的分镜表。可以复制 [模板](docs/shot-list.csv)。每行只推进一个动作。给出开头、第一次冲击、转折与结尾的镜头描述，并说明删掉哪段文字后由什么动作补足信息。按创作者要求的确认节点推进。只要方案时停在方案。
4. 确认后在本地新建 projects/题材名/，放入来源记录、行情原表、选点 CSV、分镜 JSON、音乐拍点和输出。保留已确认版本。读写本地文件前确认工具实际可用，不要声称已经看过未读取的素材。
5. 尊重指定的音乐、录音和已有片段。记录曲目版本、起点、鼓点和素材使用范围。缺少指定录音时标出缺口，未经同意不要替换。先听起音再标拍。读字、看表情可以跨拍，强走势时让角色和地图安静。
6. 从 [实现入口](docs/render.md) 选择通用轨道或编写项目自己的镜头代码。样片的旧高线见 [render.py](reference/render.py)。自定义内容先放在独立项目，不改公共示例。分拍可以改变显示速度，不能新增虚构报价、交易日或因果。
7. 交付前按约定范围检查首个转场、主冲击、参照线、结尾和指定音轨。需要短样时先输出关键段。说明数据来源、做过的检查和未试的环节。保留可重建的参数。未经授权不要向外发布成片、原始录音和私有素材。

## 给 AI 的判断示例

创作者说“我看不出这一跌有多深”，先检查端点和零线能否同时入画。创作者说“我看不懂双方为什么翻脸”，先画清谁递出提案、谁把它退回来。创作者说“节奏丢了”，先对照鼓点、屏幕上的端点速度和镜头追赶速度，再决定要不要加强效果声。

## English workflow

Read [the shot menu](docs/expressions.en.md), [SSE-03](docs/SSE-03.en.md), [the reference breakdown](reference/README.md) and [local rendering](docs/render.en.md). Work in the creator's language. State the viewer's expectation, the action that changes it and the evidence the chart adds. Cite the market series and dated sources. Separate timing from causation. Share a shot list before production when requested. Use a fresh local projects/ subfolder. Preserve approved assets and edits. Ask for missing sources or music instead of silently substituting them. Keep private inputs local. Report checks honestly and follow the creator's review and publication instructions.
