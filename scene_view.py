"""Background, price comparison and stable reading layers for an authored scene."""
import json
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np

from timeline import ease

GOLD = "#ffcb70"


@lru_cache(maxsize=1)
def coast():
    # Natural Earth 1:110m land, deci-degrees. Wrap at the date line.
    raw = json.loads((Path(__file__).parent/"assets/coast.json").read_text())
    polys = [np.int32(np.array(r)*[.6, -.6]+[1080, 540]) for r in raw]
    land = np.zeros((1080, 2160), np.uint8)
    cv.fillPoly(land, polys, 255)
    dots = np.zeros_like(land)
    for y in range(0, 1080, 9):
        dots[y, (y//9 % 2)*4::9] = 255
    dots = cv.dilate(dots, cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5)))
    shore = cv.polylines(np.zeros_like(land), polys, True, 255, 2, 16)
    base = cv.addWeighted(land, .124, cv.bitwise_and(dots, land), .19, 0)
    base = cv.addWeighted(base, 1, cv.GaussianBlur(shore, (35, 35), 5.8), .41, 0)
    base = cv.addWeighted(base, 1, shore, .13, 0)
    return cv.copyMakeBorder(cv.GaussianBlur(base, (3, 3), .58), 0, 0, 1080, 1080, cv.BORDER_WRAP)


def shortest(angle):
    return (angle+180) % 360 - 180


class Atlas:
    def __init__(self, scene, scale):
        self.scale = scale
        self.scene = scene
        self.lane = scene.lanes["map"]
        self.views = []
        for value in self.lane.values:
            if not value:
                self.views.append(None)
                continue
            x, y = scene.places[value[0]]
            if len(value)==4:
                offsets = [shortest(scene.places[k][0]-x) for k in value[:3]]
                ys = [scene.places[k][1] for k in value[:3]]
                lon = shortest(x+(min(offsets)+max(offsets))/2)
                zoom = min(1.55, 135/max(np.ptp(offsets), 1), 107/max(np.ptp(ys), 1))
                self.views.append((lon, (min(ys)+max(ys))/2, zoom))
                continue
            x2, y2 = scene.places[value[min(1, len(value)-1)]]
            dx = shortest(x2-x)
            lon = shortest(x+dx/2)
            zoom = min(1.55, 133/max(abs(dx), 1), 107/max(abs(y2-y), 1))
            self.views.append((lon, (y+y2)/2, zoom))
        h = 552*scale
        v = np.arange(h)/h
        fade = ease(v/.13)*ease((1-v)/.16)
        self.tint = np.uint8(fade[:, None, None]*np.array([245, 177, 78])[None, None, :]
                             * np.ones((1, 540*scale, 1)))

    def paint(self, img, beat, weight=1.):
        value, age, remaining = self.lane.at(beat)
        if not value:
            return
        k = int(np.searchsorted(self.lane.keys, beat, side="right"))-1
        previous = self.views[k-1] if k else None
        lon, lat, zoom = self.views[k]
        gain = 1.
        if previous:
            u = float(ease(age/min(1.3, age+remaining)))
            lon = shortest(previous[0]+shortest(lon-previous[0])*u)
            lat = previous[1]*(1-u)+lat*u
            zoom = previous[2]*(1-u)+zoom*u
        else:
            gain = float(ease(age/.35)) if self.lane.keys[k] else 1.
        if k+1 < len(self.views) and self.views[k+1] is None:
            gain *= float(ease(remaining/.35))
        s = self.scale
        mat = np.float32([[zoom/2, 0, 270-zoom*(1080+3*lon)],
                          [0, zoom/2, 268-zoom*(270-3*lat)]])*s
        m = cv.warpAffine(coast(), mat, (540*s, 552*s))
        grid = cv.multiply(cv.cvtColor(m, cv.COLOR_GRAY2BGR), self.tint, scale=gain/255)
        points = []
        for key in value[:3 if len(value)==4 else 2]:
            x, y = self.scene.places[key]
            points.append(s*np.array([270+3*zoom*shortest(x-lon), 268+3*zoom*(lat-y)]))
        ink = np.zeros_like(grid)
        for target in points[1:]:
            a, b = points[0], target
            bend = [-80, -10] if abs(b[0]-a[0]) < 70*s else [0, -93]
            mid = (a+b)/2+s*np.array(bend)
            u = np.linspace(0., 1., 101)[:, None]
            arc = np.rint((1-u)**2*a+2*(1-u)*u*mid+u*u*b).astype(np.int32)
            broken = value[-1] == "break" and len(value) == 3
            stop = 100 if broken else round(100*ease(age/min(1.45, age+remaining)))
            gap = round(45*ease(age/.94)) if broken else 0
            for part in (arc[:min(51-gap, stop+1)], arc[50+gap:stop+1]):
                if len(part) > 1:
                    cv.polylines(ink, [part], False, (65, 161, 242), 2*s, 16)
            if 0 < stop < 100:
                cv.circle(ink, arc[stop], 3*s, (202, 245, 255), -1, 16)
        for p in points:
            xy = tuple(np.rint(p).astype(int))
            phase = (age/2) % 1
            cv.circle(ink, xy, round((9+16*phase)*s),
                      tuple(c*(1-phase) for c in (80, 184, 246)), s, 16)
            cv.circle(ink, xy, 5*s, (175, 235, 255), -1, 16)
        halo = cv.GaussianBlur(cv.resize(ink, (270, 276), interpolation=3), (17, 17), 3.3)
        glow = cv.addWeighted(ink, 1, cv.resize(halo, (540*s, 552*s)), 1.6, 0)
        alpha = float(ease(age/.32)*ease(remaining/.28))
        cv.addWeighted(grid, 1, glow, gain*alpha, 0, dst=grid)
        roi = img[146*s:698*s]
        cv.addWeighted(roi, 1, grid, weight, 0, dst=roi)



def reference(img, scene, beat, camera, scale, prices_z):
    """Reveal a second history on exactly the primary's price and time axes."""
    start, end, name, rows, prices, depths = scene.comparison
    if not start <= beat < end:
        return
    _, cx, cy, dx, dy = camera
    part = (beat-start)/(end-start)
    u = float(ease((part-.08)/.42))*(len(rows)-1)
    indices = np.arange(len(rows))
    head = np.r_[np.arange(0, u), u]
    xy = np.c_[cx+dx*np.interp(head, indices, rows), cy+dy*np.interp(head, indices, depths)]
    path = np.rint(np.clip(xy*scale*2, -1e6, 1e6)).astype(np.int32)
    ink = np.zeros_like(img)
    cv.polylines(ink, [path], False, (70, 201, 255), 2*scale, 16)
    cv.circle(ink, path[-1], 5*scale, (130, 235, 255), -1, 16)
    if part >= .50:
        ix = scene.focus
        x = round((cx+dx*ix)*2*scale)
        a = round((cy+dy*prices_z[ix])*2*scale)
        b = round((cy+dy*depths[np.searchsorted(rows, ix)])*2*scale)
        for y in range(min(a,b), max(a,b), 9*scale):
            cv.line(ink, (x, y), (x, y+4*scale), (117, 166, 210), scale, 16)
        for y, color in [(a, (226,249,255)), (b, (96,205,255))]:
            cv.circle(ink, (x, y), 8*scale, color, 2*scale, 16)
    fade = 1. if scene.limit-end < .1 else ease((1-part)/.12)
    cv.addWeighted(img, 1, ink, float(ease(part/.12)*fade), 0, dst=img)


def panel(scene, pic, text, scale, beat, chapter, fallback):
    """Draw each lane without re-entering or re-keying its neighbors."""
    def read(key):
        value, age, remaining = scene.state(key, beat)
        if value is None:
            return None, 0
        alpha = round(255*ease(age/.19)*ease(remaining/.15))
        return value, (255 if age == beat and remaining > .15 else alpha)

    state = scene.state("stage", beat)
    if state[0] is not None:
        from staging import draw_stage
        draw_stage(scene, pic, text, scale, state, beat)
        return
    left, right, link = read("left"), read("right"), read("relation")
    if any(k in scene.lanes for k in ("left", "right", "relation")):
        for side, (key, alpha) in enumerate((left, right)):
            if not key:
                continue
            name, icon = scene.actors[key]
            x = 26 if not side else 514
            if icon:
                badge = icon.copy()
                badge.thumbnail((64*scale, 46*scale))
                if alpha < 255:
                    badge.putalpha(badge.getchannel("A").point(lambda v: round(v*alpha/255)))
                pic.paste(badge, (x*scale-(badge.width if side else 0),
                                  743*scale-badge.height//2), badge)
                x += -72 if side else 72
            text(x, 730, name, 24, (242,247,255,alpha), 92 if icon else 165, "rt" if side else "lt")
        if link[0]:
            text(270, 731, link[0], 23, (255,203,111,link[1]), 146, "mt")
    elif chapter:
        text(26, 732, chapter, 18, GOLD, 488)
    if scene.comparison:
        start, end, name, rows, prices, _ = scene.comparison
        if start <= beat < end:
            quote = scene.focus_quote
            if beat >= start+.50*(end-start):
                when = quote.day.strftime("%m.%d") + (" "+quote.clock if quote.clock else "")
                price = prices[np.searchsorted(rows, scene.focus)]
                text(270, 653, when, 16, "#b6cde4", 112, "mt")
                text(25, 650, f"{scene.primary}  {quote.close:,.2f}", 20, "#ecf4ff", 177)
                text(515, 650, f"{name}  {price:,.2f}", 20, GOLD, 177, "rt")
            else:
                text(270, 655, name, 18, GOLD, 462, "mt")
    for key, y, size, color in [("title", 784, 34, (250,250,255)), ("detail", 843, 23, (210,222,239))]:
        value, alpha = read(key) if key in scene.lanes else (fallback.get(key), 255)
        if value:
            text(26, y, value, size, (*color, alpha), 488)