"""Scene timing for repeated impacts and a fixed price reference."""
import math

import numpy as np

from timeline import ease


def direct(track, cfg, scene):
    from storyboard import fields, number
    runs = cfg.get("runs", [])
    if not isinstance(runs, list):
        raise ValueError("runs must be a list")
    first = track.opening["land"] if track.opening else 0
    frames = np.arange(track.frames)
    arrivals = np.ceil(track.times * track.fps - 1e-9).astype(int)
    used = set()
    scene.run_rows = used
    scene.zero_span = None
    for run in runs:
        fields(run, {"row", "beats"}, {"row", "beats"})
        row, beats = run["row"], run["beats"]
        if type(row) is not int or not first < row < len(track.data) or row in used:
            raise ValueError("Choose a unique destination row after the landing")
        if not isinstance(beats, list) or len(beats) < 2 or not all(number(v) for v in beats):
            raise ValueError("Each run needs at least two beat numbers")
        start, end = arrivals[row-1:row+1]
        if any(v < 0 or v >= scene.limit for v in beats):
            raise ValueError("Run beats outside scene")
        hits = [round((track.offset + v*track.beat)*track.fps) for v in beats]
        gaps = np.diff([start, *hits, end])
        if min(gaps) < 2 or any(g < max(4, math.ceil(.12*track.fps)) for g in gaps[1:-1]):
            raise ValueError("Separate run beats and keep them inside the selected price move")
        if scene.comparison:
            lo, hi = scene.comparison[:2]
            if max(track.times[row-1], track.offset+lo*track.beat) < min(
                    track.times[row], track.offset+hi*track.beat):
                raise ValueError("Do not group impacts during a comparison")
        dz = track.z[row] - track.z[row-1]
        if dz == 0:
            raise ValueError("Cannot score a flat observation as a move")
        # Replace the arrival cue only in the main pass. The quote still lands on time.
        used.add(row)
        track.hits = [(sec, k, i) for sec, k, i in track.hits
                      if i != row or abs(sec-track.times[row]) > 1e-7]
        kind = "strike" if dz > 0 else "lift"
        span = frames[start:end+1]
        phase = .06*(span-start)/(end-start)
        for j, h in enumerate(hits):
            half = min(max(2, round(.13*track.fps)), gaps[j]//2 if j else gaps[j],
                       gaps[j+1]//2 if j+1 < len(hits) else gaps[j+1])
            phase += .94/len(hits)*ease(.5+(span-h)/(2*half))
            cue = track.data[row].effect if j == len(hits)-1 else ""
            track.hits.append((h/track.fps, cue or kind, row))
        phase[0], phase[-1] = 0., 1.
        view = slice(start, end+1)
        track.pos[view] = row-1+phase
        track.tip[view] = track.z[row-1]+phase*dz
        # Settle the camera ahead of the first hit, follow only after the last.
        ramp = min(.35*track.fps, hits[0]-start, end-hits[-1])
        weight = ease((span-start)/ramp)*ease((end-span)/ramp)
        zoom = min(track.scale[start], 165/abs(dz))
        target = 212 + (phase-.5)*dz*zoom
        track.scale[view] += weight*(zoom-track.scale[view])
        track.y[view] += weight*(target-track.y[view])
    track.hits.sort()
    if "zero" not in cfg:
        return
    lock = cfg["zero"]
    fields(lock, {"start", "end"}, {"start", "end"})
    a, b = lock["start"], lock["end"]
    if not track.linear or not all(map(number, [a,b])) or not 0 <= a < b <= scene.limit:
        raise ValueError("zero needs --linear and a valid beat interval")
    start, end = (track.offset + v*track.beat for v in (a,b))
    resume = track.opening["resume_at"] if track.opening else track.offset
    if start < resume-1e-8:
        raise ValueError("Lock zero after the opening")
    time = frames/track.fps
    active = (time >= start-1e-8) & (time <= end+1e-8)
    if not active.any():
        raise ValueError("No frames inside zero interval")
    lead = min(.6*track.beat, max(0., start-resume))
    weight = ease((time-start+lead)/lead) if lead else active.astype(float)
    if not lead:
        weight[time >= start] = 1
    weight *= ease((end+.6*track.beat-time)/(.6*track.beat))
    if scene.comparison:
        lo, hi = scene.comparison[:2]
        if max(a-lead/track.beat, lo) < min(b+.6, hi):
            raise ValueError("Leave room between zero and comparison cameras")
    depth = track.tip[active]
    low, high = min(0., depth.min()), max(0., depth.max())
    zoom = 192/max(high-low, 1e-9)
    line = 212 - .5*(high+low)*zoom
    track.scale += weight*(zoom-track.scale)
    target = np.clip(line+track.tip*zoom, 106, 318)
    track.y += weight*(target-track.y)
    scene.zero_span = [a, b, round(float(line*2), 2)]
