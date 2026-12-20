"""Optional beat tracks. Beat zero is the first downbeat of the finished edit."""
import json
import math
from bisect import bisect_right
from pathlib import Path

import numpy as np
from PIL import Image

from timeline import ease


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def label(value, limit=40):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit or not value.isprintable():
        raise ValueError(f"Expected visible text of 1–{limit} characters: {value!r}")
    return value.strip()


def fields(obj, allowed, required=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(allowed):
        raise ValueError(f"Expected keys {sorted(required)}, allowed {sorted(allowed)}")


class Lane:
    """One key changes one property. Equal neighbors never reset a fade."""
    def __init__(self, entries, parse, limit, name):
        self.keys, self.values = [], []
        if not isinstance(entries, list):
            raise ValueError(f"{name} needs a list of [beat, value] keys")
        last = -1
        for pair in entries:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError(f"Invalid {name} key")
            beat, value = pair
            if not number(beat) or not (0 <= beat < limit and beat > last):
                raise ValueError(f"Unordered or out-of-range {name} beat: {beat}")
            last = beat
            value = None if value is None else parse(value)
            if self.values and value == self.values[-1]:
                continue
            self.keys.append(beat)
            self.values.append(value)
        self.limit = limit

    def at(self, beat):
        i = bisect_right(self.keys, beat)-1
        if i < 0:
            return None, 0., 0.
        end = self.keys[i+1] if i+1 < len(self.keys) else self.limit
        return self.values[i], beat - self.keys[i], end-beat


class Storyboard:
    def __init__(self, path, track):
        path = Path(path)
        cfg = json.loads(path.read_text(encoding="utf-8-sig"))
        fields(cfg, {"version", "unit", "actors", "places", "tracks", "comparison", "runs", "zero"}, {"version", "tracks"})
        if type(cfg["version"]) is not int or cfg["version"] != 1:
            raise ValueError("Expected scene version 1")
        self.unit = label(cfg["unit"], 21) if "unit" in cfg else ""
        from staging import colors, parse
        self.actors, self.places, self.bands = {}, {}, {}
        for kind in ("actors", "places"):
            if not isinstance(cfg.get(kind, {}), dict):
                raise ValueError(f"{kind} must be a dictionary")
        for key, actor in cfg.get("actors", {}).items():
            fields(actor, {"name", "icon", "bands"}, {"name"})
            if "bands" in actor:
                self.bands[label(key)] = colors(actor["bands"])
            icon = None
            if "icon" in actor:
                image_path = (path.parent / label(actor["icon"], 240)).resolve()
                if not image_path.is_relative_to(path.parent.resolve()):
                    raise ValueError("Keep icons inside the scene directory")
                with Image.open(image_path) as img:
                    img.thumbnail((192, 128))
                    icon = img.convert("RGBA")
            self.actors[label(key)] = (label(actor["name"], 17), icon)
        for key, xy in cfg.get("places", {}).items():
            if (not isinstance(xy, list) or len(xy) != 2 or not all(map(number, xy))
                    or abs(xy[0]) > 180 or abs(xy[1]) > 90):
                raise ValueError("Places need [longitude, latitude] in degrees")
            self.places[label(key)] = xy

        def actor_id(value):
            if label(value) not in self.actors:
                raise ValueError(f"Unknown actor: {value}")
            return value

        def route(value):
            if isinstance(value, list) and len(value)==4 and value[-1]=="fork":
                if any(label(v) not in self.places for v in value[:3]) or len(set(value[:3]))!=3:
                    raise ValueError("A fork needs three distinct places")
                return tuple(value)
            if not isinstance(value, list) or len(value) not in (1, 2, 3):
                raise ValueError("Map needs [point] or [origin, destination, mode]")
            if any(label(v) not in self.places for v in value[:2]):
                raise ValueError("Unknown place")
            if len(value) == 3 and value[2] not in ("link", "break"):
                raise ValueError("Map mode must be link or break")
            return tuple(value)

        parsers = {"title": lambda v: label(v, 34), "detail": lambda v: label(v, 60),
                   "left": actor_id, "right": actor_id, "relation": lambda v: label(v, 18),
                   "map": route, "stage": lambda v: parse(v, self.actors)}
        fields(cfg["tracks"], parsers)
        self.limit = (track.duration-track.offset)/track.beat
        self.lanes = {key: Lane(data, parsers[key], self.limit, key)
                      for key, data in cfg["tracks"].items()}
        from choreography import direct
        self.comparison = None
        if "comparison" in cfg:
            self.prepare_comparison(track, cfg["comparison"])
        direct(track, cfg, self)

    def state(self, name, beat):
        return self.lanes[name].at(beat) if name in self.lanes else (None, 0., 0.)

    def prepare_comparison(self, track, spec):
        """Align the reference to existing row indices. Never alter market observations."""
        names = {"start", "end", "name", "points"}
        fields(spec, names | {"focus", "primary"}, names)
        start, end = spec["start"], spec["end"]
        if not all(map(number, [start, end])) or not 0 <= start < end <= self.limit + 1e-8:
            raise ValueError("Invalid comparison interval")
        pts = spec["points"]
        if not isinstance(pts, list) or len(pts) < 2:
            raise ValueError("Two or more comparison samples required")
        prev = -1
        for pair in pts:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("Comparison points need [row, price]")
            i, v = pair
            if type(i) is not int or not prev < i < len(track.data):
                raise ValueError("Invalid or unordered comparison row")
            if not number(v) or (not track.linear and v <= 0):
                raise ValueError("Comparison prices must use the chart scale")
            prev = i
        first = pts[0][0]
        at = track.offset + start*track.beat
        if (track.opening and at < track.opening["resume_at"]) or track.times[prev] > at + 1e-8:
            raise ValueError("Only compare rows already revealed in the main timeline")
        rows, prices = np.array(pts, dtype=float).T
        focus = spec.get("focus", prev)
        if type(focus) is not int or focus not in rows:
            raise ValueError("Comparison focus must be a quoted reference row")
        self.focus = focus
        self.primary = label(spec.get("primary", "Main"), 18)
        self.focus_quote = track.data[focus]
        depths = -prices if track.linear else -np.log(prices)
        self.comparison = (start, end, label(spec["name"], 18), rows, prices, depths)
        # Share one transform and include both extrema during the reveal.
        beat = (np.arange(track.frames)/track.fps-track.offset)/track.beat
        ramp = min(.60, (end-start)*.22)
        weight = ease((beat-start)/ramp)
        if self.limit-end > 1/track.fps/track.beat:
            weight *= ease((end-beat)/ramp)
        last = min(len(track.data), np.searchsorted(track.times, track.offset+end*track.beat)+1)
        extent = np.r_[track.ranges[first:last].ravel(), depths]
        spread = float(np.ptp(extent))
        if not math.isfinite(spread):
            raise ValueError("Comparison price range too wide")
        zoom = min(162/max(spread, 1e-9), float(track.scale.max()))
        mid = extent.min()+spread/2
        step = 205/max(1, last-1-first)
        track.scale += weight*(zoom-track.scale)
        track.step += weight*(step-track.step)
        track.x += weight*(26+(track.pos-first)*step-track.x)
        track.y += weight*(212+(track.tip-mid)*zoom-track.y)

    def audit(self, track):
        warnings = []
        holds = {}
        for name, lane in self.lanes.items():
            holds[name] = []
            for i, (key, value) in enumerate(zip(lane.keys, lane.values)):
                if value is None:
                    continue
                duration = ((lane.keys+[self.limit])[i+1]-key)*track.beat
                holds[name].append([key, round(duration, 4)])
                if name in ("title", "detail", "relation") and duration < 1.6:
                    warnings.append(f"{name} at beat {key} lasts only {duration:.2f}s")
        hits = []
        for t, kind, row in track.hits:
            f = min(track.frames-1, math.ceil(t*track.fps-1e-9))
            before = max(0, f-max(1, round(.14*track.fps)))
            dy = float(track.y[before]-track.y[f])
            if (dy <= 0 if kind != "strike" else dy >= 0):
                warnings.append(f"Check camera direction on row {row}, frame {f}")
            hits.append(dict(frame=f, seconds=t, row=row, effect=kind, rise_540px=round(2*dy, 2)))
        return dict(frames=track.frames, fps=track.fps, seconds=track.duration,
                    holds_beat_seconds=holds, hits=hits, warnings=warnings,
                    run_rows=sorted(self.run_rows), zero_beat_range_y540=self.zero_span)