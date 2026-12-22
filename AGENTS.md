# ChartFlare 2.1

先读 ChartFlare.md。用创作者的语言交流，遵循已定方案与授权范围。新题材方向未定时，先用同一个难题比较两种拍法，说明各自让观众看到什么、容易误读什么，再给建议。已选定的方向直接细化。

- 按 01–04 选主演、配角、舞台、画风与动作。用一张同框试样说明选择。元素清单按需取用。
- 按 05–06 把关键场面写成连续镜头。景别与运镜分列，标出动机、预备、发力、反馈、后果，以及下一镜继承的状态。说明为什么在这里切镜。
- 按 07–09 制作和交接。全片可以没有行情。下文行情字段、参照、CSV、JSON、渲染器和 docs/SSE-03.md 的行情要求只用于相应方案。

## 收到题材后

1. 先写一句普通观众听得懂的疑问。观众原本以为会怎样？谁做了什么改变局势？行情能让哪种尺度、时间差或反差一眼可见？先考虑时代背景、国家博弈、产业变化和关键决策。
2. 查证史料和行情。列出标的、日期范围、单位、时区、复权或合约口径、消息公开时间和原始链接。分清同期背景和有证据的市场反应。无法查证的材料列为待核，缺少访问能力时说明具体需要的文件。
3. 先交一张能讨论的分镜表。可以复制 [模板](docs/shot-list.csv)。每行只推进一个动作。给出开头、第一次冲击、转折与结尾的镜头描述，并说明删掉哪段文字后由什么动作补足信息。按创作者要求的确认节点推进。只要方案时停在方案。
4. 确认后在本地新建 projects/题材名/，放入来源记录、行情原表、选点 CSV、分镜 JSON、音乐拍点和输出。保留已确认版本。读写本地文件前确认工具实际可用，不要声称已经看过未读取的素材。
5. 尊重指定的音乐、录音和已有片段。记录曲目版本、起点、鼓点和素材使用范围。缺少指定录音时标出缺口，未经同意不要替换。先听起音再标拍。读字、看表情可以跨拍，强走势时让角色和地图安静。
6. 自由选择实现工具，也可参考[通用轨道](docs/render.md)。样片的旧高线见 [render.py](reference/render.py)。自定义内容先放在独立项目，不改公共示例。分拍可以改变显示速度，不能新增虚构报价、交易日或因果。
7. 交付前按约定范围检查首个转场、主冲击、参照线、结尾和指定音轨。需要短样时先输出关键段。说明数据来源、做过的检查和未试的环节。保留可重建的参数。未经授权不要向外发布成片、原始录音和私有素材。

## 给 AI 的判断示例

创作者说“我看不出这一跌有多深”，先检查端点和零线能否同时入画。创作者说“我看不懂双方为什么翻脸”，先画清谁递出提案、谁把它退回来。创作者说“节奏丢了”，先对照鼓点、屏幕上的端点速度和镜头追赶速度，再决定要不要加强效果声。

## English workflow

Follow ChartFlare.md first. Cast the lead before selecting tools. A film may have no chart. All price-specific instructions apply only to chart sequences. Renderer use is optional.

Read [the shot menu](docs/expressions.en.md), [SSE-03](docs/SSE-03.en.md), [the reference breakdown](reference/README.md) and [local rendering](docs/render.en.md). Work in the creator's language. State the viewer's expectation, the action that changes it and the evidence the chart adds. Cite the market series and dated sources. Separate timing from causation. Share a shot list before production when requested. Use a fresh local projects/ subfolder. Preserve approved assets and edits. Ask for missing sources or music instead of silently substituting them. Keep private inputs local. Report checks honestly and follow the creator's review and publication instructions.
