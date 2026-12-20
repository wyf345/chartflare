"""The editorial decisions for this one film. Run from the repository root."""
import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"renderer"))
from market_cinema import encode
from starter import save, score
from timeline import Timeline, read_points, ease
from visuals import Renderer, font_file, font

GOLD, WHITE, GRAY = "#ffcd70", "#f0f5ff", "#98b2ca"
CARDS = [
    (0, "互联网热潮", "这一轮牛市的顶峰", "多久才能再越过？"),
    (4, "2000 年 3 月", "记住这条线", "纳斯达克综合指数创下收盘纪录"),
    (7, "互联网泡沫破裂", "一个多月，跌去三分之一", "科技股的热潮退了"),
    (13, "2002 年 10 月", "从顶峰跌去 78%", "只剩下 1,114.11 点"),
    (16, "重返牛市", "连续几年的反弹", "离那条线还有多远？"),
    (19, "2007 年 10 月", "七年过去，只到旧高的六成", "2,859.12 点"),
    (21, "金融危机", "又跌回一千多点", "第二次冲顶，还要再等"),
    (24, "危机之后", "从谷底重新爬升", "旧纪录还在那里"),
    (27, "再冲五千点", "那条线，又近了", "上一次站在这里，还是互联网泡沫时期"),
    (30, "2015 年 4 月 22 日", "只差 13.45 点", "收盘仍没能越过旧高"),
    (33, "2015 年 4 月 23 日", "这一等，就是 15 年", "5,056.06 点，终于刷新收盘纪录"),
]


class RecordLine(Renderer):
    def hud(self, img, t, i):
        tl = self.tl
        beat = t/tl.beat
        pic = Image.fromarray(img[:, :, ::-1].copy())
        draw = ImageDraw.Draw(pic)
        def say(x, y, label, size, color, anchor="lt"):
            while font(self.font_path, size).getlength(label) > 488:
                size -= 1
            draw.text((x,y), label, font=font(self.font_path,size), anchor=anchor, fill=color)
        for top,bottom in ((0,157),(696,960)):
            draw.rectangle((0,top,540,bottom), fill="#070a12")
        row = tl.data[i]
        say(25,30,"纳斯达克综合指数",24,WHITE)
        say(513,35,row.day.strftime("%Y.%m.%d"),19,GRAY,"rt")
        say(23,75,f"{row.close:,.2f}",53,"#ff5363" if row.close>=tl.data[max(i-1,0)].close else "#21e899")
        say(513,94,"收盘选点",18,GRAY,"rt")
        if beat >= 4:
            for x in range(0,540,15):
                draw.line((x,241,x+8,241),fill=GOLD,width=2)
            draw.rounded_rectangle((20,181,255,221),8,fill="#2b2318")
            say(31,191,"2000 年旧高   5,048.62",19,GOLD)
        _,tag,title,detail = next(c for c in reversed(CARDS) if beat>=c[0])
        say(25,727,tag,21,GOLD)
        say(24,772,title,37,WHITE)
        say(25,837,detail,21,GRAY)
        say(25,893,"CHARTFLARE",15,GRAY)
        say(513,893,"1999 — 2015",15,GRAY,"rt")
        draw.line((25,931,515,931),fill="#253244",width=3)
        draw.line((25,931,25+490*t/tl.duration,931),fill=GOLD,width=3)
        return np.asarray(pic)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--font",type=Path)
    parser.add_argument("--sfx-dir",type=Path)
    parser.add_argument("-o",type=Path,default=Path("my-nasdaq.mp4"))
    args = parser.parse_args()
    if args.o.exists():
        parser.error("Choose a new output path with -o")
    tl = Timeline(read_points(HERE/"nasdaq.csv",linear=True),108,30,linear=True)
    # One point always occupies the same vertical distance. Ease out horizontally.
    tl.scale[:] = .050
    tl.y[:] = 120.5 + (tl.tip + tl.data[4].close)*tl.scale
    tl.step[:] = 19 - 12.45*ease(tl.pos/(len(tl.data)-1))
    tl.x[:] = np.minimum(182, 32+tl.pos*tl.step)
    tl.x += (250-tl.x)*ease((tl.pos-23)/11)
    view = RecordLine(tl,"NASDAQ Composite",font_file(args.font))
    with TemporaryDirectory() as tmp:
        music = Path(tmp)/"Tideglass.wav"
        save(music,score(tl))
        encode(args.o,view,music=music,music_gain=.51,sfx_dir=args.sfx_dir)


if __name__ == "__main__":
    main()
