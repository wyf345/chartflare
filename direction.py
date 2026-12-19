"""Keep exchange chronology immutable. A separate playback clock can run backwards."""
import json
import math
from pathlib import Path

import numpy as np

from timeline import ease


def load_opening(path: Path):
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    fields = {"start", "end", "land", "beats", "rewind", "hook", "back"}
    if not isinstance(config, dict) or config.keys() != fields:
        raise ValueError("Opening fields: " + ", ".join(sorted(fields)))
    for key in ("hook", "back"):
        if not isinstance(config[key], str) or not 1 <= len(config[key].strip()) <= 38:
            raise ValueError(f"Invalid {key} caption")
    for key in ("start", "end", "land"):
        if type(config[key]) is not int:
            raise ValueError("Row numbers must be integers, counting from zero")
    for key in ("beats", "rewind"):
        n = config[key]
        if type(n) not in (int, float) or not 1 <= n <= 128:
            raise ValueError("Opening duration must be 1–128 beats per section")
    return config


def prepend(track, path, offset, *, by_distance=False):
    cfg = load_opening(path)
    lo, hi, entry = (cfg[k] for k in ("start", "end", "land"))
    if not 0 <= entry <= lo < hi < len(track.data):
        raise ValueError("Expected 0 <= land <= start < end < row count")
    fps = track.fps
    times = track.times
    begin = offset
    reverse = begin + cfg["beats"] * track.beat
    resume = reverse + cfg["rewind"] * track.beat
    delay = resume - times[entry]
    if times[-1] + delay > 900:
        raise ValueError("Film exceeds 15 minutes")
    # Allow the last impact to sound and decay before entering the reverse shot.
    hold = min(.5*track.beat, .22*(reverse-begin))
    intro = begin + (times[lo:hi+1]-times[lo]) * ((reverse-begin-hold)/(times[hi]-times[lo]))
    if min(np.diff(intro)) < 1/fps - 1e-9 or resume-reverse < 6/fps:
        raise ValueError("Opening too fast for this frame rate")

    # Preserve the authored camera during the body, including its inertia.
    # The transition travels through a wide shot fitting all earlier bars.
    track.frames = math.ceil((times[-1]+delay+4*track.beat)*fps)
    track.duration = track.frames/fps
    clock = np.arange(track.frames)/fps
    old_clock = np.arange(len(track.pos))/fps
    body = np.maximum(clock-delay, times[entry])
    def sample(series):
        return np.interp(body, old_clock, series)
    u = np.clip((clock-reverse)/(resume-reverse), 0., 1.)
    to_wide, to_local = ease(u/.26), ease((u-.73)/.27)
    focus = ease((u-.26)/.47) if by_distance else ease((u-.22)/.56)
    pre = np.interp(clock, intro, np.arange(lo, hi+1))
    pre = np.floor(pre) + ease(pre % 1)
    reverse_pos = hi + focus*(entry-hi)
    if by_distance:
        # Track screen distance on the overview, including very steep segments.
        depth = np.ptp(track.ranges[:hi+1])
        vertices = np.arange(hi, entry-1, -1)
        lengths = np.hypot(222/hi, np.diff(track.z[vertices]) * (173/max(depth, 1e-9)))
        distance = np.r_[0, np.cumsum(lengths)]
        reverse_pos = np.interp(focus*distance[-1], distance, vertices)
    pos = np.where(clock < reverse, pre, np.where(clock < resume, reverse_pos, sample(track.pos)))
    tip = np.interp(pos, np.arange(len(track.data)), track.z)
    near = track.ranges[max(0, lo-4):hi+1]
    full = track.ranges[:hi+1]
    # Render the peak in context. The inverse pass never changes the data.
    def blend(start, wide, normal):
        a = start + to_wide*(wide-start)
        return a + to_local*(sample(normal)-a)
    def fit(part):
        span = max(float(np.ptp(part)), 1e-9)
        return 173/span, float(part.min()+part.max())/2
    close_scale, center = fit(near)
    wide_scale, middle = fit(full)
    size = blend(close_scale, wide_scale, track.scale)
    anchor = blend(center, middle, track.tip-(track.y-212)/track.scale)
    track.step = blend(min(22., 166/(hi-lo)), 222/hi, track.step)
    track.x = blend(72+(pre-lo)*158/(hi-lo), 23+222*pos/hi, track.x)
    if by_distance:
        # Interpolate screen coordinates, not the product of two moving
        # transforms. A wide-to-macro rack can otherwise leave the viewport.
        track.y = blend(212+close_scale*(tip-center), 212+wide_scale*(tip-middle), track.y)
    else:
        track.y = 212 + size*(tip-anchor)
    track.scale, track.tip, track.pos = size, tip, pos
    track.times = times + delay
    if by_distance:
        track.intro_times = intro
    track.hits = [(intro[i-lo], track.data[i].effect, i)
                  for i in range(lo+1, hi+1) if track.data[i].effect]
    track.hits += [(track.times[i], p.effect, i) for i,p in enumerate(track.data)
                   if i > entry and p.effect]
    track.news = [(track.times[i], p.event) for i,p in enumerate(track.data)
                  if i >= entry and p.event]
    track.opening = dict(cfg, reverse_at=reverse, resume_at=resume)