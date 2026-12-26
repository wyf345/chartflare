# Changelog

## 第一次制作与交接

- 以三行筹码分镜演示从选题到静音 MP4。补齐默认工作范围、交接、跨频率比较与香港修改记录。

## 教学案例与复现入口

- 补充香港篇制作过程和已填分镜，修正收市片尾。分开介绍方法、定制动画与纳指专用脚本。

## 零上下文原则与视觉案例库

- 独立阅读优先。加入两段静音动画、两组关键帧及三个成片案例的文字替代，标明教学重拍与原片的区别。

## ChartFlare 3.0 · 文档重构

- 从观众和证据推导每场戏，资料表移到附录。同步改写中英文入口、专项指南、案例、模板与可选工具说明。保留旧版档案、许可、素材、命令和字段定义。版本指文档体系。

## ChartFlare 2.2 · 从事实到镜头

- 先确定能区分解释的证据，再选择表现方式。增加条件变化练习与误读诊断，移除固定主演数量、镜头数量和预填段落。


## ChartFlare 2.1 · 导演练习与分类索引

- 增补九类元素、五种画风、景别与运镜、动作五问、收市六秒分镜练习。按问题导航，分镜表拆分景别与运镜。


## ChartFlare 2.0 · 制作手册

- 新增跨工具单文件入口、六模块、香港篇修改案例、交接与验收方法。行情规范按场景选用。参考渲染器未变。


## Unreleased · 2026-12-20

- 首页改为 AI 协作制作流程，保留一支纳斯达克综合指数参考片。选镜清单和制作标准放入 docs，镜头脚本放入 reference，技术代码和测试移入 renderer。旧虚构数据仅用于回归测试。
- Start with the AI brief, one Nasdaq Composite reference film and the shot menu. Use renderer/ for code and reference/ for the shot script. The older demo entry point is retired. For earlier commands use the corresponding historical tag.

### Earlier work on this branch

- 新增[选镜手册](docs/expressions.md)与海岛三方通话示例。分镜可编排物件、国家球、双路地图、多拍冲击与零线锁定。SSE-03 更新至 3.1。
- [Shot guide](docs/expressions.en.md), illustrated props, three-way calls, branching routes, multiple impacts per observation and a fixed zero camera.

## 1.1.0 — Independent story tracks · 2026-12-19

- 标题、说明、左右双方、关系和离线地图可独立定时。新增同日分时报价、收尾对照曲线、指定音乐起点、本地录音音效和渲染前检查。原命令继续可用。见[中文分镜指南](docs/tracks.md)。
- Time headlines, supporting text, participants, relationships and offline routes separately. Compare two markets on a shared row, including intraday observations.
- Choose a music in-point and gain. Load recordings explicitly for scene effects, including the rewind. Check timing and media with `--inspect` and preview four frames before encoding.
- The former island demo was retired. See the [current rendering guide](docs/render.en.md).

## 1.0.0 — Cinematic Storytelling · 2026-12-19

- Added SSE-03 in Chinese and English. The island power example uses fictional data, original synthesized music and a bilingual script.
- Added optional JSON prologues with a timed rewind, an overview camera, a landing row, a moving marker and a separate sweep cue.
- Added chapter and supporting text columns. The new linear scale handles signed prices, a zero reference and differences in price units.
- Preserved the default logarithmic CSV path and the original SSE-02 guide. Added tests for signed quotes, ordering, invalid plans and audio boundaries.

### Included from the preview builds

- Refined bilingual project landing pages and introduced a compact visual identity.
- Added a standalone interactive timeline preview using the existing fictional example.
- Added an English-language example CSV.
- Added `starter.py` for a scored MP4, four synthesized WAVs and optional local FRED NASDAQCOM import.
- Added layered local recordings for kick, fireworks, electricity, thunder and the closing zoom. Synthesized effects work without recordings.
- Synced the browser timeline to a finished audio mix and added a recommended playlist to both guides.
