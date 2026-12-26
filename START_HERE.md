# 第一次做片，先走完一次

把 [ChartFlare.md](ChartFlare.md) 上传给聊天助手，或让能读写工程的助手先读 [AGENTS.md](AGENTS.md)。可以换成你自己的题材。

> 我想给没接触过投资的人讲清楚，为什么跌 50% 再涨 50% 还没回本？

**助手**　我会让观众看见第二次的本金变了。假设起点 100 元，不计费用和额外投入。第一拍摆四枚各值 25 元的筹码，跌去一半，拿走两枚。圈住剩下两枚，再放回一枚。四个位置一直留着，最后空一格。若观众能解释“为什么只回来一枚”，这幕就讲通了。下一步先试圈住本金的那一拍，避免两支等长箭头让人以为损益相抵。

想先看一段，就说“把筹码这一步做成静音样片”。想让助手继续完成影片，就说“按这个方向做到可播放初稿，交给你了”。已有范围以你的要求为准。

## 看看中间交付物

[三行分镜](docs/first-shot.csv) 只填完整版最前面的五列。先交代时间、观众已知、希望发生的变化、依据和画面线索。需要记录镜头、拍点和修改时再用 [14 列模板](docs/shot-list.csv)。

[播放 6 秒静音样片](https://raw.githubusercontent.com/wyf345/chartflare/main/reference/percent-demo.mp4)

![四个位置里先有四枚筹码，跌后圈住剩下两枚，涨后只回到三枚](reference/percent-frames.jpg)

第 0.5 秒有四枚。第 2.5 秒圈内两枚是新本金。第 5 秒三枚合计 75，仍空一格。若有人以为涨回 50 元，先试延长中间的停顿。若题目有追加投入或手续费，先重新计算，别照抄这三个数。

## 让本机导出 MP4

[下载仓库](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) 解压。能运行命令的助手可以直接做下面的事。只用聊天助手时，把这段交给本机执行者。需要 Python 3.10 以上、可从命令行运行且含 libx264 的 FFmpeg。在能看到 reference 文件夹的仓库根目录执行。

```sh
python -m pip install "Pillow>=10.1"
python reference/percent_demo.py
```

打开根目录生成的 percent-demo.mp4，核对上面的三帧。已有同名文件时先换名保存。找不到 ffmpeg 时先检查 ffmpeg -version。这个[小脚本](reference/percent_demo.py)专画筹码，换题需要按新关系重新设计。

[交片和换模型](ChartFlare.md#七-交片和接续) · [香港篇完整过程](reference/HONG-KONG.md) · [行情样片](docs/render.md) · [回首页](README.md)