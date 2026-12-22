# Render tools · 本地渲染工具

先看[创作流程](../README.md)和[渲染说明](../docs/render.md)。请从项目根目录运行命令。样片的取景和文案在 [reference/render.py](../reference/render.py)。

先对照分镜和预览，找到最早出现偏差的地方。以下按问题定位。

## 时间和数据有偏差

- timeline.py、direction.py、choreography.py 处理行情、倒回和拍位。

## 角色或地点接错

- storyboard.py、staging.py、scene_view.py 处理分镜、角色和地图。

## 画面和声音不同步

- visuals.py、recordings.py、market_cinema.py 处理画面、音效和编码。

## 隔离测试与交付

- preview.py 生成分镜预览。starter.py 提供旧版配乐和采样工具。

- tests/fixtures 保存测试输入，不能作为新闻或真实市场数据。

See the [English workflow](../README.en.md) and [technical guide](../docs/render.en.md). Run film commands from the project root. To run unit tests here, use `python -m unittest discover -s tests`.