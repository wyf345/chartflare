"""A quote becomes visible only when the moving tip reaches its close."""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class Point:
    day: date
    close: float
    low: float
    high: float
    beat: float
    event: str
    effect: str
    chapter: str = ""
    detail: str = ""


def read_points(path: Path, *, linear=False) -> list[Point]:
    """Read an authored, already sampled timeline. Never silently sort or resample it."""
    points = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        required = {"date", "close", "beat"}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError("CSV 需要 date,close,beat 三列")
        for line, row in enumerate(rows, 2):
            def cell(key):
                return (row.get(key) or "").strip()

            try:
                if None in row:
                    raise ValueError("列数过多，包含逗号的文字请加双引号")
                day = date.fromisoformat(cell("date"))
                close = float(cell("close"))
                high = float(cell("high") or close)
                low = float(cell("low") or close)
                beat = float(cell("beat"))
                effect = cell("effect")
                event = cell("event")
                if not all(map(math.isfinite, [low, high, close, beat])):
                    raise ValueError("报价和拍号必须为有限数值")
                if not low <= close <= high:
                    raise ValueError("要求 low ≤ close ≤ high")
                if not linear and low <= 0:
                    raise ValueError("要求 0 < low ≤ close ≤ high")
                if not points and (beat != 0 or effect):
                    raise ValueError("首行必须从第 0 拍开始，且不加效果")
                if points and (day <= points[-1].day or beat <= points[-1].beat):
                    raise ValueError("日期和拍号必须严格递增")
                if effect not in ("", "lift", "burst", "strike"):
                    raise ValueError("效果可选 lift、burst、strike 或留空")
                if effect and points:
                    previous = points[-1].close
                    if effect == "strike" and close >= previous:
                        raise ValueError("strike 只能标在下跌段")
                    if effect in ("burst", "lift") and close <= previous:
                        raise ValueError("上涨效果只能标在上涨段")
                if len(event) > 34:
                    raise ValueError("请将事件标题缩短到 34 字以内")
                chapter, detail = cell("chapter"), cell("detail")
                if len(chapter) > 24 or len(detail) > 60 or (detail and not event):
                    raise ValueError("章节最多 24 字，说明最多 60 字且须配标题")
                points.append(Point(day, close, low, high, beat, event, effect, chapter, detail))
            except ValueError as exc:
                raise ValueError(f"CSV 第 {line} 行 · {exc}") from exc
    if len(points) < 2:
        raise ValueError("至少需要两个行情点")
    return points


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Timeline:
    def __init__(self, data, bpm=108, fps=30, offset=0.0, *, linear=False, opening=None):
        if not 20 <= bpm <= 300 or fps not in (24, 30, 60) or not 0 <= offset <= 60:
            raise ValueError("BPM 20–300，帧率 24/30/60，首拍偏移 0–60 秒")
        self.data = data
        self.fps = fps
        self.beat = 60 / bpm
        self.times = offset + np.array([p.beat for p in data]) * self.beat
        if self.times[-1] > 900:
            raise ValueError("单段最长 15 分钟，请分章编排")
        if np.min(np.diff(self.times)) < 1 / fps - 1e-9:
            raise ValueError("相邻节点不足一帧，请减少采样或拉开拍号")
        self.frames = math.ceil((self.times[-1] + 4 * self.beat) * fps)
        self.duration = self.frames / fps
        self.linear = linear
        self.opening = None
        self.chapters = []
        self.details = {}
        for i, point in enumerate(data):
            if point.chapter:
                self.chapters.append((i, point.chapter))
            if point.event:
                self.details[i] = point.detail
        transform = np.asarray if linear else np.log
        self.z = -transform([p.close for p in data])
        self.ranges = -transform([[p.low, p.high] for p in data])
        if not np.isfinite(self.ranges).all():
            raise ValueError("Invalid price scale")
        span = float(np.ptp(self.ranges))
        if not math.isfinite(span):
            raise ValueError("Price range too wide")
        minimum = max(span * .07, 1e-9) if linear else .085
        self.hits = [(self.times[i], p.effect, i) for i, p in enumerate(data) if p.effect]
        self.news = [(self.times[i], p.event) for i, p in enumerate(data) if p.event]

        # Endpoints follow straight segments. Only the travel time is eased.
        times = np.arange(self.frames) / fps
        indices = np.arange(len(data))
        raw = np.interp(times, self.times, indices)
        start = np.minimum(raw.astype(int), len(data) - 2)
        u = raw - start
        punch = np.array([bool(p.effect) for p in data])[start + 1]
        self.pos = start + np.where(punch, ease(u ** 2), .74 * u + .26 * ease(u))
        self.tip = np.interp(self.pos, indices, self.z)

        # A delayed low-pass camera absorbs small oscillations. At the end the
        # field of view opens enough to show the complete price path and wicks.
        center = self.tip.copy()
        radius = np.empty_like(center)
        for k, value in enumerate(self.tip):
            if k:
                center[k] = center[k-1] + (value - center[k-1]) * (1 - math.exp(-4 / fps))
            left, right = max(0, k - 2 * fps), k + fps // 3 + 1
            radius[k] = max(minimum, np.max(np.abs(self.tip[left:right] - center[k])))
        kernel = np.hanning(fps * 2 + 1)
        size = np.convolve(np.pad(radius, fps, mode="edge"), kernel/kernel.sum(), mode="valid")
        overview = ease((times - self.times[-1] - .4*self.beat) / (2.6*self.beat))
        wide = max(span, minimum if linear else .08)
        anchor = (1-overview)*center + overview*(self.ranges.min()+self.ranges.max())/2
        self.scale = (1-overview)*93/np.maximum(size, np.abs(center-self.tip)*.97) + overview*187/wide
        self.step = (1-overview)*12 + overview*229/(len(data)-1)
        self.x = (1-overview)*(101+49*ease(self.pos/6)) + overview*249
        self.y = 212 + self.scale*(self.tip-anchor)

        if opening:
            from direction import prepend
            prepend(self, opening, offset)

    def camera(self, frame):
        pos, x, y = self.pos[frame], self.x[frame], self.y[frame]
        dx, dy = self.step[frame], self.scale[frame]
        return pos, x-pos*dx, y-self.tip[frame]*dy, dx, dy
