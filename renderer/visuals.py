"""Straight chart segments, delayed camera, and seeded particle effects."""
from __future__ import annotations

import math
import os
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from timeline import ease

# BGR, from body and outline through wick, glow, and bright core.
UP = ((35, 17, 148), (73, 43, 226), (49, 26, 116), (54, 20, 234), (173, 169, 247))
DOWN = ((65, 125, 4), (116, 229, 7), (55, 113, 5), (98, 240, 0), (223, 250, 135))


def font_file(custom=None):
    candidates = [custom] if custom else [
        Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts" / "msyhbd.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    for path in candidates:
        if Path(path).is_file():
            return str(path)
    raise ValueError("请用 --font 指定支持字幕语言的 TTF、TTC 或 OTF 字体")


@lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(path, size)


def bloom(base, ink, gain=1.0):
    h, w = ink.shape[:2]
    for div, strength in ((3, .85), (11, .95), (25, 1.05)):
        small = cv.resize(ink, (w//div, h//div), interpolation=cv.INTER_AREA)
        blur = cv.GaussianBlur(small, (7, 7), 1.5)
        cv.addWeighted(base, 1, cv.resize(blur, (w, h)), strength*gain, 0, dst=base)
    cv.add(base, ink, dst=base)


def lightning(ink, tip, age, seed, scale):
    if not -.1 <= age < .25:
        return
    rng = np.random.default_rng(seed)
    strength = float(np.interp(age, [-.1, 0, .04, .25], [0, 1, .78, 0]))

    def branch(a, b, amplitude, depth):
        pts = np.array([a, b], dtype=float)
        for _ in range(depth):
            line = np.empty((len(pts)*2-1, 2))
            line[::2] = pts
            line[1::2] = (pts[:-1]+pts[1:])/2 + rng.normal(
                size=(len(pts)-1, 2)) * [amplitude, amplitude*.39]
            pts = line
            amplitude *= .57
        return np.rint(pts).astype(np.int32)

    source = (scale*(85 if seed%3 else 448), -4)
    path = branch(source, tip, 54*scale, 6)
    count = round(2 + 63*min(1, 1+age*10))
    for j in range(12, count, 12):
        end = path[j] + np.array([(-1)**(j//12)*127, 101])*scale
        arm = branch(path[j], end, scale*21, 5)
        cv.polylines(ink, [arm], False, (220*strength, 150*strength, 80*strength), scale, cv.LINE_AA)
    for width, color in [(8, (116, 52, 19)), (4, (255, 186, 100)), (2, (255, 255, 255))]:
        cv.polylines(ink, [path[:count]], False, tuple(v*strength for v in color),
                     width*scale, cv.LINE_AA)


@lru_cache(maxsize=40)
def velocities(seed, count):
    rng = np.random.default_rng(seed)
    angle = np.arange(count)*2*np.pi/count + rng.random(count)*.075
    speed = rng.uniform(270, 980, count)
    return (np.c_[np.cos(angle)*speed, np.sin(angle)*speed*.8-24],
            rng.uniform(2, 5, (count, 1)), rng.uniform(.39, .95, count))


def shell(ink, origin, age, seed, size, scale):
    if not 0 < age < .95:
        return
    velocity, drag, life = velocities(seed, int(176*size))

    def position(t):
        travel = -np.expm1(-drag*t)/drag
        return np.rint(origin + scale*(velocity*travel*size + [0, 205*t*t])).astype(int)

    head, tail = position(age), position(max(0, age-.094))
    middle = position(max(0, age-.027))
    alpha = ease((life-age)/.45)*min(1, age/.035)
    for i in np.flatnonzero(alpha > .04):
        a = float(alpha[i])
        cv.line(ink, tail[i], middle[i], (16*a, 94*a, 196*a), scale, cv.LINE_AA)
        cv.line(ink, middle[i], head[i], (120*a, 223*a, 255*a), scale, cv.LINE_AA)
        if i%7 == 0:
            cv.circle(ink, head[i], scale*2, (192*a, 241*a, 255*a), -1, cv.LINE_AA)


class Renderer:
    def __init__(self, timeline, title, path, width=540):
        self.tl = timeline
        self.title = title
        self.font_path = path
        self.scale = width//540
        self.width, self.height = width, 960*self.scale
        self.atlas = None
        if timeline.scene and "map" in timeline.scene.lanes:
            from scene_view import Atlas
            self.atlas = Atlas(timeline.scene, self.scale)
        self.background = np.empty((self.height, width, 3), np.uint8)
        for k, color in enumerate(([6, 17, 8], [4, 10, 6], [5, 12, 7])):
            self.background[:, :, k] = np.interp(np.linspace(0, 2, self.height),
                                                  [0, 1, 2], color)[:, None]

    def frame(self, f):
        tl, scale = self.tl, self.scale
        pos, cx, cy, step, zoom = tl.camera(f)
        size = 2*scale
        t = f/tl.fps
        img = self.background.copy()
        ink = np.zeros_like(img)
        for sy in range(158, 793, 89):
            cv.line(img, (0, sy*scale), (self.width, sy*scale), (27, 20, 19), 1)
        active = [(t-mark, kind, idx) for mark, kind, idx in tl.hits if -.1 <= t-mark <= 1]
        opening = tl.opening
        reverse = opening and opening["reverse_at"] <= t < opening["resume_at"]
        beat = (t-tl.offset)/tl.beat
        if self.atlas:
            weight = 1.
            if opening:
                weight = 1-.68*float(ease((t-opening["reverse_at"])/.19) *
                                      ease((opening["resume_at"]-t)/.2))
            self.atlas.paint(img, beat, weight)
        if reverse:
            active = []
            # A dim continuation and a warm tracking head make time direction legible.
            idx = np.arange(math.floor(pos)+1, opening["end"]+1)
            if len(idx):
                ghost = np.r_[pos, idx]
                path = np.rint(np.c_[cx+step*ghost, cy+zoom*np.r_[tl.tip[f], tl.z[idx]]]
                               *size).astype(np.int32)
                u = (t-opening["reverse_at"])/(opening["resume_at"]-opening["reverse_at"])
                strength = float(ease(u*5)*ease((.88-u)*5))
                cv.polylines(img, [path], False, tuple(round(k*strength) for k in (130,95,54)),
                             2*scale, cv.LINE_AA)
        if tl.linear and 86 < cy < 332:
            level = round(cy*size)
            for x0 in range(0,self.width,15*scale):
                cv.line(img,(x0,level),(x0+9*scale,level),(58,156,213),scale)
            cv.putText(img,"0",(14*scale,level-6*scale),cv.FONT_HERSHEY_SIMPLEX,
                       .62*scale,(96,210,255),scale*2,cv.LINE_AA)
        tip = np.rint([tl.x[f]*size, tl.y[f]*size]).astype(int)
        first = max(0, math.floor(-cx/step)-1)
        tip_color = UP[-1]
        prev = None
        for idx in range(first, math.ceil(pos)+1):
            u = min(pos, idx)
            x = (cx+step*u)*size
            z = tl.tip[f] if u < idx else tl.z[idx]
            y = (cy+zoom*z)*size
            # The contact wave decays into older bars. Text and the tip remain fixed.
            for age, kind, _ in active:
                if kind == "strike" and 0 < age < .37:
                    dist = (tip[0]-x)/scale
                    x += 10*scale*math.sin(47*age-dist*.03)*math.exp(-age*9-dist/122)*min(1, dist/24)
            point = np.rint([x, y]).astype(int)
            if prev is not None:
                fill, rim, wick, glow, tip_color = UP if y <= prev[1] else DOWN
                fraction = u-idx+1
                half = int(.43*step*size*fraction)
                top, bottom = sorted([prev[1], point[1]])
                if half >= 1:
                    lows, highs = (cy+zoom*tl.ranges[idx])*size
                    upper = round(top + fraction*min(0, highs-top))
                    lower = round(bottom + fraction*max(0, lows-bottom))
                    cv.line(img, (point[0], upper), (point[0], lower), wick, scale)
                    p, q = (point[0]-half, top), (point[0]+half, bottom)
                    cv.rectangle(img, p, q, fill, -1)
                    cv.rectangle(img, p, q, rim, scale)
                cv.line(ink, prev, point, glow, 2*scale, cv.LINE_AA)
                cv.line(ink, prev, point, tip_color, scale, cv.LINE_AA)
            prev = point
        if reverse:
            tip_color = (105, 225, 255)
            cv.circle(ink, tip, 11*scale, (52, 159, 235), 2*scale, cv.LINE_AA)
        cv.circle(ink, tip, 4*scale, tip_color, -1, cv.LINE_AA)
        bloom(img, ink)
        if active:
            ink.fill(0)
            for age, kind, idx in active:
                if kind == "strike":
                    seed = idx
                    if tl.scene and idx in tl.scene.run_rows:
                        seed += round((t-age)*tl.fps)
                    lightning(ink, tip, age, seed, scale)
                    continue
                if age < 0 or any(k == "strike" and -.1 < a < age for a, k, _ in active):
                    continue
                anchor = (math.ceil((t-age)*tl.fps-1e-9) if tl.scene
                          else round((t-age)*tl.fps))
                origin = np.array([tl.x[anchor], tl.y[anchor]])*size
                if age < .24:
                    a = 1-age/.24
                    length = int(116*scale*a)
                    cv.line(ink, tip-[length, 0], tip+[length, 0], (74*a, 178*a, 250*a), scale)
                    cv.line(ink, tip, tip+[0, length], (70*a, 165*a, 248*a), scale*4)
                shell(ink, origin, age-.035, idx, 1 if kind=="burst" else .54, scale)
                if kind == "burst":
                    for side in (-1, 1):
                        shell(ink, origin+[side*102*scale, 48*scale],
                              age-.18-side*.035, 301+idx+side, .54, scale)
            bloom(img, ink, 1.55)
        if tl.scene and tl.scene.comparison:
            from scene_view import reference
            reference(img, tl.scene, beat, tl.camera(f), scale, tl.z)
        if tl.scene and tl.scene.zero_span:
            start, end, _ = tl.scene.zero_span
            if start <= beat <= end:
                level = round(cy*size)
                cv.rectangle(img, (8*scale,level-12*scale), (39*scale,level+11*scale),
                             (110,205,255), -1)
                cv.putText(img, "0", (17*scale,level+6*scale), cv.FONT_HERSHEY_SIMPLEX,
                           .55*scale,(24,14,6),2*scale,cv.LINE_AA)
        return self.hud(img, t, int(pos))

    def hud(self, img, t, i):
        scale, tl = self.scale, self.tl
        data = tl.data
        item = data[i]
        pic = Image.fromarray(cv.cvtColor(img, cv.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pic, "RGBA")
        gold, muted = "#ffcc79", "#a3afc1"
        for start, end in [(0, 146), (698, 960)]:
            draw.rectangle((0, start*scale, self.width, end*scale), (7, 8, 13, 255 if tl.scene else 226))
        def text(x, y, label, h, color, width, align="lt"):
            while h > 8 and font(self.font_path, h*scale).getlength(label) > width*scale:
                h -= 1
            if tl.scene and isinstance(color, tuple) and len(color) == 4 and color[3] != 255:
                # Drawing RGBA directly into RGB ignores alpha in some Pillow builds.
                if color[3] == 0:
                    return
                layer = Image.new("RGBA", pic.size)
                ImageDraw.Draw(layer).text((x*scale, y*scale), label, fill=color,
                                           font=font(self.font_path, h*scale), anchor=align)
                pic.paste(layer, (0, 0), layer)
            else:
                draw.text((x*scale, y*scale), label, fill=color,
                          font=font(self.font_path, h*scale), anchor=align)

        opening = tl.opening
        prologue = opening and t < opening["resume_at"]
        rewind = prologue and t >= opening["reverse_at"]
        reference = data[opening["land"] if opening else 0].close
        delta = item.close-reference
        label = f"{delta:+,.2f}" if tl.linear else f"{100*delta/reference:+.2f}%"
        text(26, 26, self.title, 23, "#f1f3fa", 328)
        if rewind:
            text(26, 72, opening["back"], 32, gold, 478)
        else:
            stamp = item.day.strftime("%Y.%m.%d") + ("  "+item.clock if item.clock else "")
            text(512, 31, stamp, 17, muted, 176, "rt")
            color = "#ff445d" if item.close >= data[max(0,i-1)].close else "#14e78c"
            text(24, 66, f"{item.close:,.2f}", 50, color, 294)
            if not prologue:
                unit = tl.scene.unit if tl.scene else ""
                caption = ("DELTA" if tl.linear else "FROM START") + (" · "+unit if unit else "")
                text(512, 70, caption, 13, muted, 180, "rt")
                text(512, 94, label, 23, gold, 174, "rt")
        chapter = next((ch for row,ch in reversed(tl.chapters) if row <= i), None)
        if prologue:
            text(26, 732, "REWIND" if rewind else "PROLOGUE", 15, gold, 480)
            text(26, 774, opening["hook"], 33, "#f8f9fc", 488)
        else:
            if not tl.scene:
                text(26, 732, chapter or f"{data[0].day.year}   /   {item.day.year}", 17, gold, 480)
            row = next((r for r in reversed(tl.details) if r <= i and
                        (not opening or r >= opening["land"])), None)
            if tl.scene:
                from scene_view import panel
                fallback = {} if row is None else dict(title=data[row].event, detail=tl.details[row])
                panel(tl.scene, pic, text, scale, (t-tl.offset)/tl.beat, chapter, fallback)
            elif row is not None:
                progress = float(ease((t-tl.times[row])/.22))
                alpha = int(255*progress)
                text(26, 774+round(12*(1-progress)), data[row].event, 33, (248,249,252,alpha), 488)
                text(26, 836, tl.details[row], 22, (187,206,224,alpha), 488)
        text(26, 894, "ChartFlare", 14, muted, 250)
        text(512, 894, ("LINEAR" if tl.linear else "LOG") + "   /   SSE-03", 14, muted, 200, "rt")
        draw.line((26*scale,930*scale,514*scale,930*scale),fill="#293745",width=2*scale)
        draw.line((26*scale,930*scale,(26+488*t/tl.duration)*scale,930*scale),fill=gold,width=2*scale)
        return np.asarray(pic)