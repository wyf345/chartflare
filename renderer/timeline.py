"""A quote becomes visible only when the moving tip reaches its close."""
from __future__ import annotations

import csv
import math
import re
from datetime import time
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
    clock: str = ""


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
                clock = cell("time")
                if clock:
                    if not re.fullmatch(r"[0-9]{2}:[0-9]{2}(:[0-9]{2})?", clock):
                        raise ValueError("time must be HH:MM or HH:MM:SS")
                    time.fromisoformat(clock)
                if points:
                    prev = points[-1]
                    if day < prev.day or beat <= prev.beat:
                        raise ValueError("日期和拍号必须严格递增")
                    if day == prev.day and (not clock or not prev.clock or
                            time.fromisoformat(clock) <= time.fromisoformat(prev.clock)):
                        raise ValueError("同日记录必须提供严格递增的 time")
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
                points.append(Point(day, close, low, high, beat, event, effect, chapter, detail, clock))
            except ValueError as exc:
                raise ValueError(f"CSV 第 {line} 行 · {exc}") from exc
    if len(points) < 2:
        raise ValueError("至少需要两个行情点")
    return points


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def flow(times, rows, punch):
    """Harmonic tangents for unbroken travel. Preserve every authored arrival."""
    gaps = np.diff(rows)
    slopes = 1.0 / gaps
    tangents = np.r_[slopes[0], 2/(gaps[:-1]+gaps[1:]), slopes[-1]]
    i = np.clip(np.searchsorted(rows, times, side="right")-1, 0, len(gaps)-1)
    u = np.clip((times-rows[i])/gaps[i], 0, 1)
    s = ease(u) + gaps[i]*u*(1-u)*((1-u)*tangents[i]-u*tangents[i+1])
    # Let an impact accelerate late, but always travel in the lead-in.
    attack = np.minimum(.58, .31/gaps[i])
    return i + np.where(punch, .25*s + .75*ease(1-(1-u)/attack), s)


class Timeline:
    def __init__(self, data, bpm=108, fps=30, offset=0.0, *, linear=False, opening=None, scene=None):
        if not 20 <= bpm <= 300 or fps not in (24, 30, 60) or not 0 <= offset <= 60:
            raise ValueError("BPM 20–300，帧率 24/30/60，首拍偏移 0–60 秒")
        self.offset = offset
        self.scene = None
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
        if scene is not None:
            self.pos = flow(times, self.times, punch)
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
        if scene is not None:
            # Pull the camera clock back locally. During an impulse the lens
            # stays on its pre-impact reference, then catches up monotonically.
            cam_time = times.copy()
            for instant, _, _ in self.hits:
                left = np.searchsorted(times, instant-.35)
                right = np.searchsorted(times, instant+.36)
                window = times[left:right]
                hold = min(.20, instant-self.times[0])
                # Smoothly clamp to a fixed view for the last part of the leg.
                # Even tiny moves after a crash must keep their true direction.
                dt = window-instant+hold
                pad = min(.05, hold/2)
                ramp = np.maximum(dt, 0) + np.maximum(pad-abs(dt), 0)**2/(4*pad)
                lag = ramp*ease((instant+.36-window)/.33)
                cam_time[left:right] = np.minimum(cam_time[left:right], window-lag)
            cam_time = np.maximum.accumulate(cam_time)
            anchor = np.interp(cam_time, times, anchor)
            self.scale = np.interp(cam_time, times, self.scale)
            self.scale = np.minimum(self.scale, 102/np.maximum(abs(self.tip-anchor), 1e-12))
        self.step = (1-overview)*12 + overview*229/(len(data)-1)
        self.x = (1-overview)*(101+49*ease(self.pos/6)) + overview*249
        self.y = 212 + self.scale*(self.tip-anchor)

        if opening:
            from direction import prepend
            prepend(self, opening, offset, by_distance=scene is not None)
        if scene is not None:
            self._align_quotes()
            from storyboard import Storyboard
            self.scene = Storyboard(scene, self)

    def _align_quotes(self):
        """Land on each quote for at least one frame, never before its timestamp.

        Resampling a position curve through a non-integer intro offset can
        otherwise jump straight over a short-lived extreme at low frame rates.
        """
        start = self.opening["land"] if self.opening else 0
        arrivals = np.ceil(self.times[start:]*self.fps-1e-9).astype(int)
        if np.any(np.diff(arrivals) < 1):
            raise ValueError("Two quotes would share a frame")
        frames = np.arange(arrivals[0], self.frames)
        index = np.minimum(np.searchsorted(arrivals, frames, side="right"), len(arrivals)-1)
        punch = np.array([bool(p.effect) for p in self.data[start:]])[index]
        pos = start + flow(frames/self.fps, arrivals/self.fps, punch)
        if self.opening:
            first = self.opening["start"]
            marks = np.ceil(self.intro_times*self.fps-1e-9).astype(int)
            lead = np.arange(marks[0], marks[-1]+1)
            raw = np.interp(lead, marks, np.arange(len(marks)))
            self.pos[lead] = first + np.floor(raw) + ease(raw % 1)
        self.pos[frames] = pos
        tip = np.interp(self.pos, np.arange(len(self.data)), self.z)
        self.y = np.clip(self.y + (tip-self.tip)*self.scale, 106, 318)
        self.tip = tip

    def camera(self, frame):
        pos, x, y = self.pos[frame], self.x[frame], self.y[frame]
        dx, dy = self.step[frame], self.scale[frame]
        return pos, x-pos*dx, y-self.tip[frame]*dy, dx, dy